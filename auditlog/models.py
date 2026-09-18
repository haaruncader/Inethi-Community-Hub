from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _


class AuditLog(models.Model):
    class Action(models.TextChoices):
        LOGIN = 'login', _('Login')
        LOGOUT = 'logout', _('Logout')
        ACCOUNT_CREATED = 'account_created', _('Account created')
        RESEARCHER_APPLICATION = 'researcher_application', _('Researcher application submitted')
        RESEARCHER_APPROVED = 'researcher_approved', _('Researcher approved')
        RESEARCHER_REJECTED = 'researcher_rejected', _('Researcher rejected')
        JOB_CREATED = 'job_created', _('Job created')
        JOB_DELETED = 'job_deleted', _('Job deleted')
        SURVEY_CREATED = 'survey_created', _('Survey created')
        SURVEY_DELETED = 'survey_deleted', _('Survey deleted')
        SURVEY_UPDATED = 'survey_updated', _('Survey updated')
        SURVEY_CLOSED = 'survey_closed', _('Survey closed')
        SURVEY_ADMIN_DELETED = 'survey_admin_deleted', _('Survey deleted by admin')
        JOB_CLOSED = 'job_closed', _('Job closed')
        JOB_REPORT_SUBMITTED = 'job_report_submitted', _('Job report submitted')
        JOB_REPORT_REVIEWED = 'job_report_reviewed', _('Job report reviewed')

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='audit_logs',
    )
    action = models.CharField(max_length=40, choices=Action.choices)
    object_type = models.CharField(max_length=100, blank=True)
    object_id = models.PositiveBigIntegerField(null=True, blank=True)
    description = models.TextField()
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['action', '-created_at']),
            models.Index(fields=['user', '-created_at']),
        ]

    def __str__(self):
        return f'{self.get_action_display()} — {self.description[:80]}'
