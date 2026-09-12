from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.shortcuts import render, redirect
from django.utils.translation import gettext as _
from .models import AuditLog


@login_required
def audit_log_list(request):
    if request.user.role != 'admin':
        messages.error(request, _('Only admins can access audit logs.'))
        return redirect('landing')

    query = request.GET.get('q', '').strip()
    action = request.GET.get('action', '').strip()

    logs = AuditLog.objects.select_related('user').all()
    if query:
        search_filter = (
            Q(description__icontains=query)
            | Q(object_type__icontains=query)
            | Q(user__email__icontains=query)
        )
        if query.isdigit():
            search_filter |= Q(object_id=int(query))
        logs = logs.filter(search_filter)
    if action:
        logs = logs.filter(action=action)

    return render(request, 'auditlog/audit_log_list.html', {
        'logs': logs[:300],
        'query': query,
        'selected_action': action,
        'actions': AuditLog.Action.choices,
    })
