from .models import AuditLog


def record_action(user, action, description, object_type='', object_id=None, request=None):
    ip_address = None
    if request is not None:
        forwarded = request.META.get('HTTP_X_FORWARDED_FOR')
        ip_address = forwarded.split(',')[0].strip() if forwarded else request.META.get('REMOTE_ADDR')
    return AuditLog.objects.create(
        user=user if getattr(user, 'is_authenticated', False) else None,
        action=action,
        object_type=object_type,
        object_id=object_id,
        description=description,
        ip_address=ip_address,
    )
