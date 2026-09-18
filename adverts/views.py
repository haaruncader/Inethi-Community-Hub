from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.utils.translation import gettext as _
from django.utils import timezone
from .models import Advert, Application, InterviewSlot
from .forms import ApplicationForm, AdvertForm, InterviewSlotForm
from notifications.services import notify_user
from tags.models import Tag
from auditlog.models import AuditLog
from auditlog.services import record_action

def advert_list(request):
    query = request.GET.get('q', '').strip()
    tag_slug = request.GET.get('tag', '')
    experience = request.GET.get('experience', '')

    now = timezone.now()
    if request.user.is_authenticated and request.user.role == 'admin':
        adverts = Advert.objects.all()
    elif request.user.is_authenticated:
        adverts = Advert.objects.filter(
            Q(author=request.user) |
            Q(is_active=True, end_date__isnull=True) |
            Q(is_active=True, end_date__gt=now)
        )
    else:
        adverts = Advert.objects.filter(is_active=True).filter(Q(end_date__isnull=True) | Q(end_date__gt=now))
    adverts = adverts.order_by('-created_at')

    if query:
        adverts = adverts.filter(
            Q(title__icontains=query) | Q(summary__icontains=query) | Q(skills_needed__icontains=query)
        )
    if tag_slug:
        adverts = adverts.filter(tags__slug=tag_slug)
    if experience:
        adverts = adverts.filter(experience_level=experience)

    all_tags = Tag.objects.filter(adverts__isnull=False).distinct()

    return render(request, 'adverts/advert_list.html', {
        'adverts': adverts,
        'query': query,
        'all_tags': all_tags,
        'selected_tag': tag_slug,
        'selected_experience': experience,
        'experience_choices': Advert.EXPERIENCE_CHOICES,
    })

@login_required
def advert_detail(request, pk):
    """View to see full job details and apply with contact info"""
    advert = get_object_or_404(Advert, pk=pk)
    if advert.end_date and advert.end_date <= timezone.now() and request.user != advert.author and request.user.role != 'admin':
        messages.error(request, _("This job has expired."))
        return redirect('advert_list')
    if not advert.is_active and request.user != advert.author and request.user.role != 'admin':
        messages.error(request, _("This job is closed."))
        return redirect('advert_list')
    has_applied = Application.objects.filter(advert=advert, applicant=request.user).exists()

    if request.method == 'POST':
        if has_applied:
            messages.error(request, _("You have already applied for this job."))
            return redirect('advert_detail', pk=pk)

        if advert.author == request.user:
            messages.error(request, _("You cannot apply to your own job listing."))
            return redirect('advert_detail', pk=pk)

        form = ApplicationForm(request.POST)
        if form.is_valid():
            application = form.save(commit=False)
            application.advert = advert
            application.applicant = request.user
            application.save()
            
            notify_user(
                advert.author, 
                _("%(user)s applied to your job: %(title)s") % {'user': request.user, 'title': advert.title}, 
                'job_activity', 
                link=f'/adverts/{advert.pk}/'
            )
            messages.success(request, _("Application submitted successfully!"))
            return redirect('advert_detail', pk=pk)
    else:
        form = ApplicationForm()

    return render(request, 'adverts/advert_detail.html', {
        'advert': advert,
        'form': form,
        'has_applied': has_applied,
        'my_application': Application.objects.filter(advert=advert, applicant=request.user).first(),
        'total_applications': advert.applications.count(),
        'applications': advert.applications.all() if advert.author == request.user else None
    })

@login_required
def advert_delete(request, pk):
    """Show a confirmation page and delete a job for its owner or an admin."""
    if request.user.role == 'admin':
        advert = get_object_or_404(Advert, pk=pk)
        redirect_url = 'advert_list'
    else:
        advert = get_object_or_404(Advert, pk=pk, author=request.user)
        redirect_url = 'profile'

    if request.method == 'POST':
        title = advert.title
        advert_id = advert.pk
        advert.delete()
        record_action(
            request.user,
            AuditLog.Action.JOB_DELETED,
            f"{'Administrator deleted' if request.user.role == 'admin' else 'Deleted'} job '{title}' ({advert_id}).",
            object_type='Advert',
            object_id=advert_id,
            request=request,
        )
        messages.success(request, _("Job '%(title)s' was deleted.") % {'title': title})
        return redirect(redirect_url)

    return render(request, 'adverts/advert_delete_confirm.html', {'advert': advert, 'is_admin': request.user.role == 'admin'})

@login_required
def advert_close(request, pk):
    advert = get_object_or_404(Advert, pk=pk, author=request.user)
    if request.method == 'POST':
        advert.is_active = False
        advert.save(update_fields=['is_active'])
        messages.success(request, _("Job closed successfully."))
    return redirect('advert_detail', pk=pk)

@login_required
def advert_create(request):
    """View to post a new job listing"""
    if request.method == 'POST':
        form = AdvertForm(request.POST)
        if form.is_valid():
            advert = form.save(commit=False)
            advert.author = request.user
            advert.save()
            record_action(
                request.user,
                AuditLog.Action.JOB_CREATED,
                f"Created job '{advert.title}' ({advert.pk}).",
                object_type='Advert',
                object_id=advert.pk,
                request=request,
            )
            messages.success(request, _("Job advert created successfully!"))
            return redirect('advert_detail', pk=advert.pk)
    else:
        form = AdvertForm()

    return render(request, 'adverts/advert_form.html', {'form': form})   


@login_required
def advert_edit(request, pk):
    advert = get_object_or_404(Advert, pk=pk)

    if request.user != advert.author:
        messages.error(request, _("You do not have permission to edit this job."))
        return redirect('advert_detail', pk=pk)

    if request.method == 'POST':
        form = AdvertForm(request.POST, instance=advert)
        if form.is_valid():
            form.save()
            messages.success(request, _("Job listing updated successfully!"))
            return redirect('advert_detail', pk=advert.pk)
    else:
        form = AdvertForm(instance=advert)
    return render(request, 'adverts/advert_edit.html', {'form': form, 'advert': advert})


@login_required
def profile_view(request):
    """User profile page showing posted jobs and job applications"""
    posted_adverts = Advert.objects.filter(author=request.user).order_by('-created_at')
    my_applications = Application.objects.filter(applicant=request.user).select_related('advert').order_by('-applied_at')
    posted_surveys = request.user.surveys.all()

    return render(request, 'adverts/profile.html', {
        'posted_adverts': posted_adverts,
        'my_applications': my_applications,
        'posted_surveys': posted_surveys,
    })

@login_required
def manage_interview_slots(request, pk):
    """Job poster creates available interview slots for their advert"""
    advert = get_object_or_404(Advert, pk=pk, author=request.user)

    if request.method == 'POST':
        form = InterviewSlotForm(request.POST)
        if form.is_valid():
            slot = form.save(commit=False)
            slot.advert = advert
            slot.save()
            messages.success(request, _("Interview slot added."))
            return redirect('manage_interview_slots', pk=pk)
    else:
        form = InterviewSlotForm()

    slots = advert.interview_slots.all()
    return render(request, 'adverts/manage_interview_slots.html', {
        'advert': advert,
        'form': form,
        'slots': slots,
    })

@login_required
def accept_application(request, application_id):
    application = get_object_or_404(Application, id=application_id, advert__author=request.user)
    application.status = 'accepted'
    application.save()

    notify_user(
        application.applicant,
        _("Your application for %(title)s was accepted! Choose an interview time.") % {'title': application.advert.title},
        'job_activity',
        link=f'/adverts/{application.advert.pk}/available-slots/'
    )
    messages.success(
        request, 
        _("%(name)s has been accepted. They can now book an interview slot.") % {'name': application.full_name}
    )
    return redirect('advert_detail', pk=application.advert.pk)

@login_required
def reject_application(request, application_id):
    application = get_object_or_404(Application, id=application_id, advert__author=request.user)
    application.status = 'rejected'
    application.save()

    notify_user(
        application.applicant,
        _("Your application for %(title)s was not successful this time.") % {'title': application.advert.title},
        'job_activity'
    )
    messages.success(request, _("%(name)s has been rejected.") % {'name': application.full_name})
    return redirect('advert_detail', pk=application.advert.pk)

@login_required
def view_available_slots(request, pk):
    advert = get_object_or_404(Advert, pk=pk)
    application = Application.objects.filter(advert=advert, applicant=request.user, status='accepted').first()

    if not application:
        messages.error(request, _("You need to be accepted for this job before booking an interview."))
        return redirect('advert_detail', pk=pk)

    available_slots = advert.interview_slots.filter(is_booked=False)
    my_slot = advert.interview_slots.filter(application=application).first()

    return render(request, 'adverts/available_slots.html', {
        'advert': advert,
        'available_slots': available_slots,
        'my_slot': my_slot,
    })

@login_required
def book_slot(request, slot_id):
    slot = get_object_or_404(InterviewSlot, id=slot_id, is_booked=False)
    application = Application.objects.filter(advert=slot.advert, applicant=request.user, status='accepted').first()

    if not application:
        messages.error(request, _("You need to be accepted for this job before booking an interview."))
        return redirect('advert_detail', pk=slot.advert.pk)

    already_booked = InterviewSlot.objects.filter(advert=slot.advert, application=application).exists()
    if already_booked:
        messages.error(request, _("You've already booked an interview slot for this job."))
        return redirect('view_available_slots', pk=slot.advert.pk)

    slot.is_booked = True
    slot.booked_by = request.user
    slot.application = application
    slot.save()

    notify_user(
        slot.advert.author,
        _("%(user)s booked an interview for %(title)s on %(time)s") % {
            'user': request.user, 
            'title': slot.advert.title, 
            'time': f"{slot.start_time:%d %b %Y %H:%M}"
        },
        'job_activity',
        link=f'/adverts/{slot.advert.pk}/interview-slots/'
    )
    notify_user(
        request.user,
        _("Interview confirmed for %(title)s on %(time)s") % {
            'title': slot.advert.title, 
            'time': f"{slot.start_time:%d %b %Y %H:%M}"
        },
        'job_activity',
        link=f'/adverts/{slot.advert.pk}/available-slots/'
    )

    messages.success(request, _("Interview booked!"))
    return redirect('view_available_slots', pk=slot.advert.pk)

@login_required
def my_interviews(request):
    """Dashboard of all interviews the user is involved in, as applicant or poster"""
    as_applicant = InterviewSlot.objects.filter(booked_by=request.user)
    as_poster = InterviewSlot.objects.filter(advert__author=request.user, is_booked=True)

    return render(request, 'adverts/my_interviews.html', {
        'as_applicant': as_applicant,
        'as_poster': as_poster,
    })

@login_required
def cancel_slot(request, slot_id):
    """Job author cancels a booked interview slot, freeing it back up"""
    slot = get_object_or_404(InterviewSlot, id=slot_id, advert__author=request.user)

    if slot.is_booked:
        notify_user(
            slot.booked_by,
            _("Your interview for %(title)s on %(time)s was cancelled by the employer.") % {
                'title': slot.advert.title, 
                'time': f"{slot.start_time:%d %b %Y %H:%M}"
            },
            'job_activity'
        )

    slot.is_booked = False
    slot.booked_by = None
    slot.application = None
    slot.save()

    messages.success(request, _("Interview slot cancelled and freed up."))
    return redirect('manage_interview_slots', pk=slot.advert.pk)

@login_required
def delete_slot(request, slot_id):
    """Job author deletes an unbooked slot entirely"""
    slot = get_object_or_404(InterviewSlot, id=slot_id, advert__author=request.user, is_booked=False)
    slot.delete()
    messages.success(request, _("Slot removed."))
    return redirect('manage_interview_slots', pk=slot.advert.pk)

@login_required
def reschedule_booking(request, slot_id):
    """Applicant cancels their own booking, freeing the slot, so they can pick a different one"""
    slot = get_object_or_404(InterviewSlot, id=slot_id, booked_by=request.user)

    notify_user(
        slot.advert.author,
        _("%(user)s rescheduled their interview for %(title)s (was %(time)s)") % {
            'user': request.user, 
            'title': slot.advert.title, 
            'time': f"{slot.start_time:%d %b %Y %H:%M}"
        },
        'job_activity',
        link=f'/adverts/{slot.advert.pk}/interview-slots/'
    )

    slot.is_booked = False
    slot.booked_by = None
    slot.application = None
    slot.save()

    messages.success(request, _("Booking cancelled — pick a new time below."))
    return redirect('view_available_slots', pk=slot.advert.pk)