from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext as _
from .models import Workshop, WorkshopSignup
from .forms import WorkshopForm
from django.db.models import Q
from tags.models import Tag
from django.utils import timezone

def workshop_list(request):
    Workshop.objects.filter(end_time__lt=timezone.now()).delete()

    query = request.GET.get('q', '').strip()
    tag_slug = request.GET.get('tag', '')
    format_filter = request.GET.get('format', '')

    workshops = Workshop.objects.filter(is_active=True).order_by('start_time')

    if query:
        workshops = workshops.filter(
            Q(title__icontains=query) | Q(description__icontains=query)
        )
    if tag_slug:
        workshops = workshops.filter(tags__slug=tag_slug)
    if format_filter:
        workshops = workshops.filter(format=format_filter)

    all_tags = Tag.objects.filter(workshops__isnull=False).distinct()

    return render(request, 'workshops/workshop_list.html', {
        'workshops': workshops,
        'all_tags': all_tags,
        'selected_tag': tag_slug,
        'selected_format': format_filter,
        'query': query,
    })

def workshop_detail(request, pk):
    workshop = get_object_or_404(Workshop, pk=pk)

    if workshop.end_time < timezone.now():
        workshop.delete()
        messages.info(request, "This workshop has ended and been removed.")
        return redirect('workshop_list')

    has_signed_up = False
    if request.user.is_authenticated:
        has_signed_up = WorkshopSignup.objects.filter(workshop=workshop, participant=request.user).exists()

    return render(request, 'workshops/workshop_detail.html', {
        'workshop': workshop,
        'has_signed_up': has_signed_up,
    })


@login_required
def signup_for_workshop(request, pk):
    workshop = get_object_or_404(Workshop, pk=pk)

    if not workshop.is_open:
        messages.error(request, _("This workshop is no longer open for signups."))
        return redirect('workshop_detail', pk=pk)

    signup_obj, created = WorkshopSignup.objects.get_or_create(workshop=workshop, participant=request.user)
    if created:
        messages.success(request, _("You're signed up for this workshop!"))
    else:
        messages.info(request, _("You're already signed up."))

    return redirect('workshop_detail', pk=pk)


@login_required
def workshop_cancel_signup(request, pk):
    workshop = get_object_or_404(Workshop, pk=pk)
    WorkshopSignup.objects.filter(workshop=workshop, participant=request.user).delete()
    messages.success(request, _("Signup cancelled."))
    return redirect('workshop_detail', pk=pk)


@login_required
def workshop_create(request):
    if request.user.role not in ('researcher', 'admin'):
        messages.error(request, _("Only researchers and admins can create workshops."))
        return redirect('workshop_list')

    if request.method == 'POST':
        form = WorkshopForm(request.POST)
        if form.is_valid():
            workshop = form.save(commit=False)
            workshop.researcher = request.user
            workshop.save()
            messages.success(request, _("Workshop created."))
            return redirect('workshop_detail', pk=workshop.pk)
    else:
        form = WorkshopForm()

    return render(request, 'workshops/workshop_form.html', {'form': form})


@login_required
def workshop_attendees(request, pk):
    workshop = get_object_or_404(Workshop, pk=pk, researcher=request.user)
    signups = workshop.signups.select_related('participant')
    return render(request, 'workshops/workshop_attendees.html', {
        'workshop': workshop,
        'signups': signups,
    })


@login_required
def workshop_delete(request, pk):
    workshop = get_object_or_404(Workshop, pk=pk)

    if not (request.user == workshop.researcher or request.user.role == 'admin'):
        messages.error(request, _("You don't have permission to delete this workshop."))
        return redirect('workshop_detail', pk=pk)

    if request.method == 'POST':
        workshop.delete()
        messages.success(request, _("Workshop deleted."))
        return redirect('workshop_list')

    return redirect('workshop_detail', pk=pk)

@login_required
def workshop_edit(request, pk):
    workshop = get_object_or_404(Workshop, pk=pk)

    if request.user != workshop.researcher:
        messages.error(request, "Only the workshop's creator can edit it.")
        return redirect('workshop_detail', pk=pk)

    if request.method == 'POST':
        form = WorkshopForm(request.POST, instance=workshop)
        if form.is_valid():
            form.save()
            messages.success(request, "Workshop updated.")
            return redirect('workshop_detail', pk=pk)
    else:
        form = WorkshopForm(instance=workshop)

    return render(request, 'workshops/workshop_form.html', {'form': form, 'editing': True})