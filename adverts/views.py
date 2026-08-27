from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Advert, Application
from .forms import ApplicationForm, AdvertForm
from notifications.services import notify_user

# def advert_list(request):
#     """View to list all posted job adverts"""
#     adverts = Advert.objects.all().order_by('-created_at')
#     return render(request, 'adverts/advert_list.html', {'adverts': adverts})


def advert_list(request):
    """View to list and search all posted job adverts"""
    query = request.GET.get('q', '').strip()
    adverts = Advert.objects.all().order_by('-created_at')

    if query:
        adverts = adverts.filter(
            Q(title__icontains=query) |
            Q(summary__icontains=query) |
            Q(skills_needed__icontains=query)
        )

    return render(request, 'adverts/advert_list.html', {
        'adverts': adverts,
        'query': query
    })

@login_required
def advert_detail(request, pk):
    """View to see full job details and apply with contact info"""
    advert = get_object_or_404(Advert, pk=pk)
    has_applied = Application.objects.filter(advert=advert, applicant=request.user).exists()

    if request.method == 'POST':
        if has_applied:
            messages.error(request, "You have already applied for this job.")
            return redirect('advert_detail', pk=pk)

        if advert.author == request.user:
            messages.error(request, "You cannot apply to your own job listing.")
            return redirect('advert_detail', pk=pk)

        form = ApplicationForm(request.POST)
        if form.is_valid():
            application = form.save(commit=False)
            application.advert = advert
            application.applicant = request.user
            application.save()
            # notify advert creator of appliaction
            notify_user(advert.author, f"{request.user} applied to your job: {advert.title}", 'job_activity', link=f'/adverts/{advert.pk}/')
            messages.success(request, "Application submitted successfully!")
            return redirect('advert_detail', pk=pk)
    else:
        form = ApplicationForm()

    return render(request, 'adverts/advert_detail.html', {
        'advert': advert,
        'form': form,
        'has_applied': has_applied,
        'total_applications': advert.applications.count(),
        'applications': advert.applications.all() if advert.author == request.user else None
    })


@login_required
def advert_delete(request, pk):
    """View to delete a job advert posted by the user"""
    advert = get_object_or_404(Advert, pk=pk, author=request.user)
    
    if request.method == 'POST':
        advert.delete()
        messages.success(request, "Job advert deleted successfully!")
        return redirect('profile')
        
    return redirect('profile')

@login_required
def advert_create(request):
    """View to post a new job listing"""
    # prevent regular users from posting jobs
    if request.user.role not in ('admin', 'researcher'):
        messages.error(request, 'Only researchers and admins can post jobs')
        return redirect('advert_list')
    
    if request.method == 'POST':
        form = AdvertForm(request.POST)
        if form.is_valid():
            advert = form.save(commit=False)
            advert.author = request.user
            advert.save()
            messages.success(request, "Job advert created successfully!")
            return redirect('advert_detail', pk=advert.pk)
    else:
        form = AdvertForm()

    return render(request, 'adverts/advert_form.html', {'form': form})    


@login_required
def profile_view(request):
    """User profile page showing posted jobs and job applications"""
    posted_adverts = Advert.objects.filter(author=request.user).order_by('-created_at')
    my_applications = Application.objects.filter(applicant=request.user).select_related('advert').order_by('-applied_at')
    my_survey_signups = request.user.survey_signups.select_related('survey').order_by('-signed_up_at')
    posted_surveys = request.user.surveys.all()

    return render(request, 'adverts/profile.html', {
        'posted_adverts': posted_adverts,
        'my_applications': my_applications,
        'my_survey_signups': my_survey_signups,
        'posted_surveys': posted_surveys,
    })