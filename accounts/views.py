from django.shortcuts import render, redirect
from django.contrib.auth import login as auth_login
from django.contrib.auth.views import LoginView
from .forms import SignUpForm, LoginForm, ResearcherApplicationForm
from .models import ResearcherApplication
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext as _
import time
from django.shortcuts import render
from .models import User
from adverts.models import Advert
from surveys.models import Survey
from research.models import ResearchTopic


def landing_page(request):
    if not request.user.is_authenticated:
        return render(request, 'index.html')

    stats = {
        'researcher_count': User.objects.filter(role='researcher').count(),
        'user_count': User.objects.count(),
        'job_count': Advert.objects.count(),
        'survey_count': Survey.objects.count(),
    }

    topics = list(ResearchTopic.objects.all())
    featured_topic = None
    if topics:
        rotation_index = int(time.time() // (2 * 3600)) % len(topics)
        featured_topic = topics[rotation_index]

    return render(request, 'home.html', {
        'stats': stats,
        'featured_topic': featured_topic,
    })

def signup(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        print('Form errors', form.errors)
        if form.is_valid():
            user = form.save()
            print('user', user.email)
            auth_login(request, user)
            return redirect('advert_list')
        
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
        return redirect('advert_list')

    existing = ResearcherApplication.objects.filter(user=request.user, status='pending').first()
    if existing:
        messages.info(request, _("You have a pending application"))
        return redirect('advert_list')

    if request.method == "POST":
        form = ResearcherApplicationForm(request.POST)
        if form.is_valid():
            application = form.save(commit=False)
            application.user = request.user
            application.save()
            messages.success(request, _("Your application has been submitted"))
            return redirect("advert_list")
    else:
        form = ResearcherApplicationForm()

    return render(request, 'apply-researcher.html', {'form': form})

def settings_view(request):
    return render(request, 'settings.html')