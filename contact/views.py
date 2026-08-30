from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import ContactInfo
from .forms import ContactInfoForm


def contact_view(request):
    contacts = ContactInfo.objects.all()
    return render(request, 'contact/contact.html', {'contacts': contacts})


@login_required
def contact_create(request):
    if request.user.role != 'admin':
        messages.error(request, "Only admins can add contacts.")
        return redirect('contact_view')

    if request.method == 'POST':
        form = ContactInfoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Contact added.")
            return redirect('contact_view')
    else:
        form = ContactInfoForm()

    return render(request, 'contact/contact_form.html', {'form': form, 'editing': False})


@login_required
def contact_edit(request, pk):
    if request.user.role != 'admin':
        messages.error(request, "Only admins can edit contacts.")
        return redirect('contact_view')

    contact = get_object_or_404(ContactInfo, pk=pk)
    if request.method == 'POST':
        form = ContactInfoForm(request.POST, instance=contact)
        if form.is_valid():
            form.save()
            messages.success(request, "Contact updated.")
            return redirect('contact_view')
    else:
        form = ContactInfoForm(instance=contact)

    return render(request, 'contact/contact_form.html', {'form': form, 'editing': True})


@login_required
def contact_delete(request, pk):
    if request.user.role != 'admin':
        messages.error(request, "Only admins can delete contacts.")
        return redirect('contact_view')

    contact = get_object_or_404(ContactInfo, pk=pk)
    if request.method == 'POST':
        contact.delete()
        messages.success(request, "Contact removed.")
    return redirect('contact_view')