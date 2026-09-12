from django.contrib.auth.signals import user_logged_in, user_logged_out
from django.dispatch import receiver

from .models import AuditLog


@receiver(user_logged_in)
def log_login(sender, request, user, **kwargs):
    ip = request.META.get('REMOTE_ADDR') if request else None
    AuditLog.objects.create(
        user=user,
        action=AuditLog.Action.LOGIN,
        description=f"{user.email} logged in.",
        object_type='User',
        object_id=user.pk,
        ip_address=ip,
    )


@receiver(user_logged_out)
def log_logout(sender, request, user, **kwargs):
    ip = request.META.get('REMOTE_ADDR') if request else None
    AuditLog.objects.create(
        user=user,
        action=AuditLog.Action.LOGOUT,
        description=f"{user.email} logged out.",
        object_type='User',
        object_id=getattr(user, 'pk', None),
        ip_address=ip,
    )
