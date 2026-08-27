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
    participant_limit = models.PositiveIntegerField(null=True, blank=True)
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
        if self.participant_limit is not None and self.signups.count() >= self.participant_limit:
            return False
        return True

    @property
    def spots_left(self):
        if self.participant_limit is None:
            return None
        return max(self.participant_limit - self.signups.count(), 0)


class SurveySignup(models.Model):
    survey = models.ForeignKey(Survey, on_delete=models.CASCADE, related_name='signups')
    participant = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='survey_signups',
    )
    signed_up_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['survey', 'participant'],
                name='unique_survey_participant',
            )
        ]
        ordering = ['-signed_up_at']

    def __str__(self):
        return f'{self.participant.email} -> {self.survey.title}'
