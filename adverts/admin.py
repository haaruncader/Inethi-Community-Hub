from django.contrib import admin
from .models import Advert, Application
from auditlog.models import AuditLog
from auditlog.services import record_action

@admin.register(Advert)
class AdvertAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'payment_type', 'budget_or_rate', 'experience_level', 'created_at')
    list_filter = ('experience_level', 'payment_type', 'project_type')
    search_fields = ('title', 'skills_needed', 'summary')

    def has_delete_permission(self, request, obj=None):
        return request.user.is_authenticated and request.user.role == 'admin'

    def delete_model(self, request, obj):
        title, object_id = obj.title, obj.pk
        super().delete_model(request, obj)
        record_action(
            request.user,
            AuditLog.Action.JOB_DELETED,
            f"Administrator deleted job '{title}' ({object_id}) from Django admin.",
            object_type='Advert',
            object_id=object_id,
            request=request,
        )


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('advert', 'full_name', 'phone_number', 'applied_at')
    list_filter = ('applied_at',)
    search_fields = ('full_name', 'phone_number', 'advert__title')