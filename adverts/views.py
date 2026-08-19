from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Advert, Application
from .forms import ApplicationForm

def advert_list(request):
    """View to list all posted job adverts"""
    adverts = Advert.objects.all().order_by('-created_at')
    return render(request, 'adverts/advert_list.html', {'adverts': adverts})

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