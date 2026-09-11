from django.conf import settings
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from tags.models import Tag


class Workshop(models.Model):
    class Format(models.TextChoices):
        IN_PERSON = 'in_person', _('In-Person')
        ONLINE = 'online', _('Online')

    researcher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='workshops',
    )
    title = models.CharField(max_length=200)
    description = models.TextField()
    format = models.CharField(max_length=10, choices=Format.choices, default=Format.IN_PERSON)
    location = models.CharField(max_length=255, blank=True, help_text=_("Address, for in-person workshops"))
    online_link = models.URLField(blank=True, help_text=_("Meeting link, for online workshops"))
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    capacity = models.PositiveIntegerField(null=True, blank=True, help_text=_("Leave blank for unlimited"))
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    tags = models.ManyToManyField(Tag, blank=True, related_name='workshops')
    class Meta:
        ordering = ['start_time']

    def __str__(self):
        return self.title

    @property
    def is_open(self):
        if not self.is_active:
            return False
        if self.start_time <= timezone.now():
            return False
        if self.capacity is not None and self.signups.count() >= self.capacity:
            return False
        return True

    @property
    def spots_left(self):
        if self.capacity is None:
            return None
        return max(self.capacity - self.signups.count(), 0)


class WorkshopSignup(models.Model):
    workshop = models.ForeignKey(Workshop, on_delete=models.CASCADE, related_name='signups')
    participant = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='workshop_signups',
    )
    signed_up_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['workshop', 'participant'],
                name='unique_workshop_participant',
            )
        ]
        ordering = ['-signed_up_at']

    def __str__(self):
        return f'{self.participant.email} -> {self.workshop.title}'