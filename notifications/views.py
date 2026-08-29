from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.utils.translation import gettext as _
from .models import Notification, Announcement
from .forms import AnnouncementForm
from .services import notify_all_users


@login_required
def notification_list(request):
    notifications = request.user.notifications.all()
    return render(request, 'notification_list.html', {'notifications': notifications})


@login_required
def mark_read(request, notification_id):
    notification = get_object_or_404(Notification, id=notification_id, recipient=request.user)
    notification.is_read = True
    notification.save()
    return redirect('notification_list')


@login_required
def mark_all_read(request):
    request.user.notifications.filter(is_read=False).update(is_read=True)
    return redirect('notification_list')


@login_required
def create_announcement(request):
    if request.user.role not in ('admin', 'researcher'):
        messages.error(request, _("You don't have permission to post announcements."))
        return redirect('landing')

    if request.method == 'POST':
        form = AnnouncementForm(request.POST)
        if form.is_valid():
            announcement = form.save(commit=False)
            announcement.author = request.user
            announcement.save()

            notify_all_users(
                message=_("New announcement: %(title)s") % {'title': announcement.title},
                notification_type='announcement',
                exclude_user=request.user
            )
            messages.success(request, _("Announcement posted."))
            return redirect('landing')
    else:
        form = AnnouncementForm()

    return render(request, 'create_announcement.html', {'form': form})