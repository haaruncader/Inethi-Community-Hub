from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, ResearcherApplication
from django.utils import timezone
from notifications.services import notify_user

# Register your models here.
class CustomUserAdmin(UserAdmin):
    model = User
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Role', {'fields': ('role',)}),
        ('Permissions', {'fields': ('is_staff', 'is_active', 'is_superuser')}),
     )

    add_fieldsets = (
        (None, {'classes': ('wide',), 'fields': ('email', 'password1', 'password2','role')}),
    )

    list_display = ('email', 'is_staff')
    ordering = ('email',)
    search_fields = ('email',)


class ResearcherApplicationAdmin(admin.ModelAdmin):
    list_display = ('user', 'institution', 'institution_id', 'research_area', 'motivation_preview', 'status', 'submitted_at')
    list_filter = ('status',)
    actions = ['approve_applications', 'reject_applications']

    @admin.display(description="Motivation")
    def motivation_preview(self, obj):
        return(obj.motivation[:50] + '...') if len(obj.motivation) > 50 else obj.motivation

    @admin.action(description="Approve selected applications")
    def approve_applications(self, request, queryset):
        for application in queryset.filter(status='pending'):
            if not application.user.email:
                self.message_user(request, f"Cannot approve {application.user}: no email on file", level='error')
                continue

            application.status = 'approved'
            application.reviewed_at = timezone.now()
            application.reviewed_by = request.user
            application.save()

            application.user.role = 'researcher'
            application.user.save()

            notify_user(application.user, "Your researcher application was approved!", 'application_status')

    @admin.action(description="Reject selected applications")
    def reject_applications(self, request, queryset):
        applications = queryset.filter(status='pending')
        for application in applications:
            notify_user(application.user, "Your researcher application has been rejected.", 'application_status')

        applications.update(status='rejected', reviewed_at=timezone.now(), reviewed_by=request.user)


admin.site.register(User, CustomUserAdmin)
admin.site.register(ResearcherApplication, ResearcherApplicationAdmin)
admin.site.site_header = "ComHub Administration"
admin.site.site_title = "ComHub Admin"
admin.site.index_title = "Dashboard"