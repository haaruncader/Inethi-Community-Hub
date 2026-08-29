from django.shortcuts import render, redirect
from django.contrib.auth import login as auth_login
from django.contrib.auth.views import LoginView
from .forms import SignUpForm, LoginForm, ResearcherApplicationForm
from .models import ResearcherApplication
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext as _

def landing_page(request):
    return render(request, 'index.html')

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