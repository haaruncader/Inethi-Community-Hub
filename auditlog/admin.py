from django.contrib import admin
from .models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('created_at', 'action', 'user', 'object_type', 'object_id', 'description')
    list_filter = ('action', 'created_at')
    search_fields = ('user__email', 'description', 'object_type', 'object_id')
    readonly_fields = [field.name for field in AuditLog._meta.fields]
