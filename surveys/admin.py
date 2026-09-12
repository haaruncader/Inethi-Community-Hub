from django.contrib import admin
from .models import Survey
from auditlog.models import AuditLog
from auditlog.services import record_action


@admin.register(Survey)
class SurveyAdmin(admin.ModelAdmin):
    list_display = ('title', 'researcher', 'topic', 'is_active', 'closing_date', 'created_at')
    list_filter = ('is_active', 'topic')
    search_fields = ('title', 'description', 'topic', 'researcher__email')

    def has_delete_permission(self, request, obj=None):
        return request.user.is_authenticated and request.user.role == 'admin'

    def delete_model(self, request, obj):
        title, object_id = obj.title, obj.pk
        super().delete_model(request, obj)
        record_action(
            request.user,
            AuditLog.Action.SURVEY_DELETED,
            f"Administrator deleted survey '{title}' ({object_id}) from Django admin.",
            object_type='Survey',
            object_id=object_id,
            request=request,
        )
