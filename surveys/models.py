from django.conf import settings
from django.db import models
from django.utils import timezone


class Survey(models.Model):
    researcher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='surveys',
    )
    title = models.CharField(max_length=200)
    description = models.TextField()
    topic = models.CharField(max_length=120, blank=True)
    estimated_minutes = models.PositiveIntegerField(default=10)
    survey_link = models.URLField(max_length=500)
    closing_date = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    @property
    def is_open(self):
        if not self.is_active:
            return False
        if self.closing_date and self.closing_date <= timezone.now():
            return False
        return True
