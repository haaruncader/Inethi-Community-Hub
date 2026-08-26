from django.contrib.auth import get_user_model
from .models import Notification

User = get_user_model()


def notify_user(user, message, notification_type, link=None):
    Notification.objects.create(
        recipient=user,
        message=message,
        notification_type=notification_type,
        link=link
    )


def notify_all_users(message, notification_type, link=None, exclude_user=None):
    users = User.objects.all()
    if exclude_user:
        users = users.exclude(pk=exclude_user.pk)
    Notification.objects.bulk_create([
        Notification(recipient=u, message=message, notification_type=notification_type, link=link)
        for u in users
    ])