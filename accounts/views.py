from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login as auth_login
from django.contrib.auth.views import LoginView
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.conf import settings
import time
from .forms import SignUpForm, LoginForm, ResearcherApplicationForm, ResearcherSignUpForm, AdminSignUpForm
from .models import User, ResearcherApplication
from adverts.models import Advert
from surveys.models import Survey
from research.models import ResearchTopic
from notifications.services import notify_user
from moderation.models import Report
from workshops.models import Workshop, WorkshopSignup
from research.models import Comment
from django.utils.translation import gettext as _
from auditlog.models import AuditLog
from auditlog.services import record_action

def landing_page(request):
    if not request.user.is_authenticated:
        return render(request, 'index.html')

    stats = {
        'researcher_count': User.objects.filter(role='researcher').count(),
        'user_count': User.objects.count(),
        'job_count': Advert.objects.count(),
        'survey_count': Survey.objects.count(),
        'workshop_count': Workshop.objects.count(),
    }

    my_stats = {
        'jobs_applied': request.user.job_applications.count(),
        'surveys_joined': Survey.objects.filter(is_active=True).count(),
        'workshops_joined': WorkshopSignup.objects.filter(participant=request.user).count(),
    }

    researcher_stats = None
    if request.user.role in ('researcher', 'admin'):
        researcher_stats = {
            'active_workshops': Workshop.objects.filter(researcher=request.user, is_active=True).count(),
            'topic_comments': Comment.objects.filter(topic__author=request.user).count(),
        }

    topics = list(ResearchTopic.objects.all())
    featured_topic = None
    if topics:
        rotation_index = int(time.time() // (2 * 3600)) % len(topics)
        featured_topic = topics[rotation_index]

    featured_comments = []
    if featured_topic:
        featured_comments = featured_topic.comments.select_related('author').all()

    return render(request, 'home.html', {
        'stats': stats,
        'my_stats': my_stats,
        'researcher_stats': researcher_stats,
        'featured_topic': featured_topic,
        'featured_comments': featured_comments,
    })

def signup(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        print('Form errors', form.errors)
        if form.is_valid():
            user = form.save()
            print('user', user.email)
            auth_login(request, user)
            record_action(
                user,
                AuditLog.Action.ACCOUNT_CREATED,
                f"Created user account for {user.email}.",
                object_type='User',
                object_id=user.pk,
                request=request,
            )
            return redirect('home')
        
    else:
        form = SignUpForm()

    return render(request, 'signup.html', {'form': form})

class EmailLoginView(LoginView):
    template_name= 'login.html'
    authentication_form= LoginForm

@login_required
def apply_researcher(request):
    if request.user.role != 'user':
        messages.info(request, _("You already have researcher or admin access"))
        return redirect('home')

    existing = ResearcherApplication.objects.filter(user=request.user, status='pending').first()
    if existing:
        messages.info(request, _("You have a pending application"))
        return redirect('home')

    if request.method == "POST":
        form = ResearcherApplicationForm(request.POST)
        if form.is_valid():
            application = form.save(commit=False)
            application.user = request.user
            application.save()
            record_action(
                request.user,
                AuditLog.Action.RESEARCHER_APPLICATION,
                f"Submitted researcher application for {request.user.email}.",
                object_type='ResearcherApplication',
                object_id=application.pk,
                request=request,
            )
            messages.success(request, _("Your application has been submitted"))
            return redirect("home")
    else:
        form = ResearcherApplicationForm()

    return render(request, 'apply-researcher.html', {'form': form})

def researcher_signup(request):
    if request.method == 'POST':
        form = ResearcherSignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            application = ResearcherApplication.objects.create(
                user=user,
                institution=form.cleaned_data['institution'],
                institution_id=form.cleaned_data['institution_id'],
                research_area=form.cleaned_data['research_area'],
                motivation=form.cleaned_data['motivation'],
            )
            print("debug:", application.id)
            auth_login(request, user)
            record_action(
                user,
                AuditLog.Action.ACCOUNT_CREATED,
                f"Created researcher applicant account for {user.email}.",
                object_type='User',
                object_id=user.pk,
                request=request,
            )
            record_action(
                user,
                AuditLog.Action.RESEARCHER_APPLICATION,
                f"Submitted researcher application for {user.email}.",
                object_type='ResearcherApplication',
                object_id=application.pk,
                request=request,
            )
            messages.success(request, "Account created! Your researcher application has been submitted for review.")
            return redirect('landing')
    else:
        form = ResearcherSignUpForm()

    return render(request, 'researcher_signup.html', {'form': form})

def admin_signup(request):
    if request.method == 'POST':
        form = AdminSignUpForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = 'admin'
            user.is_staff = True
            user.is_superuser = True
            user.save()
            auth_login(request, user)
            record_action(
                user,
                AuditLog.Action.ACCOUNT_CREATED,
                f"Created admin account for {user.email}.",
                object_type='User',
                object_id=user.pk,
                request=request,
            )
            messages.success(request, "Admin account created.")
            return redirect('landing')
    else:
        form = AdminSignUpForm()

    return render(request, 'admin_signup.html', {'form': form})

@login_required
def review_applications(request):
    if request.user.role != 'admin':
        messages.error(request, "Only admins can review this page.")
        return redirect('landing')

    applications = ResearcherApplication.objects.filter(status='pending').select_related('user')
    reports = Report.objects.filter(status='pending').select_related('reporter', 'content_type')

    return render(request, 'review_applications.html', {
        'applications': applications,
        'reports': reports,
    })
@login_required
def approve_researcher_application(request, application_id):
    if request.user.role != 'admin':
        messages.error(request, 'Only admins can review error requests')
        return redirect('landing')
    
    application = get_object_or_404(ResearcherApplication, id=application_id, status = 'pending')

    if not application.user.email:
        messages.error(request,"Researchers must have an email on file")
        return redirect('review-applications')
    
    application.status = 'approved'
    application.reviewed_at = timezone.now()
    application.reviewed_by = request.user
    application.save()

    application.user.role = 'researcher'
    application.user.save()

    record_action(
        request.user,
        AuditLog.Action.RESEARCHER_APPROVED,
        f"Approved {application.user.email} as a researcher.",
        object_type='ResearcherApplication',
        object_id=application.pk,
        request=request,
    )

    notify_user(application.user, "Your researcher application was approved!", 'application_status')
    messages.success(request, f"{application.user} approved as researcher.")
    return redirect('review_applications')


@login_required
def reject_researcher_application(request, application_id):
    if request.user.role != 'admin':
        messages.error(request, "Only admins can reject applications.")
        return redirect('landing')

    application = get_object_or_404(ResearcherApplication, id=application_id, status='pending')
    application.status = 'rejected'
    application.reviewed_at = timezone.now()
    application.reviewed_by = request.user
    application.save()

    record_action(
        request.user,
        AuditLog.Action.RESEARCHER_REJECTED,
        f"Rejected researcher application for {application.user.email}.",
        object_type='ResearcherApplication',
        object_id=application.pk,
        request=request,
    )

    notify_user(application.user, "Your researcher application was not approved.", 'application_status')
    messages.success(request, f"{application.user}'s application rejected.")
    return redirect('review_applications')

def settings_view(request):
    return render(request, 'settings.html')



