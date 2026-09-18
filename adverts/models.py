from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from tags.models import Tag

class Advert(models.Model):
    EXPERIENCE_CHOICES = [
        ('BEGINNER', _('Beginner')),
        ('INTERMEDIATE', _('Intermediate')),
        ('EXPERT', _('Expert')),
    ]

    PAYMENT_CHOICES = [
        ('HOURLY', _('Hourly Rate')),
        ('FIXED', _('Fixed Price')),
    ]

    PROJECT_TYPE_CHOICES = [
        ('ONE_TIME', _('One-time project')),
        ('ONGOING', _('Ongoing project')),
    ]

    # Job Provider Info
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='adverts')
    title = models.CharField(max_length=200)
    summary = models.TextField(help_text=_("Detailed job description"))
    
    # Work Parameters
    duration = models.CharField(max_length=100, help_text=_("e.g., 1-3 months, Less than 1 month"))
    experience_level = models.CharField(max_length=20, choices=EXPERIENCE_CHOICES, default='BEGINNER')
    
    # Pricing
    payment_type = models.CharField(max_length=10, choices=PAYMENT_CHOICES, default='FIXED')
    budget_or_rate = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        validators=[MinValueValidator(0)],
        help_text=_("Rate or price in ZAR")
    )
    
    # Requirements & Categorization
    project_type = models.CharField(max_length=20, choices=PROJECT_TYPE_CHOICES, default='ONE_TIME')
    skills_needed = models.CharField(max_length=255, help_text=_("e.g. Python, Django, Graphic Design"))
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    end_date = models.DateTimeField(null=True, blank=True, help_text=_("When this job stops accepting applications."))
    is_active = models.BooleanField(default=True)

    @property
    def is_open(self):
        return self.is_active and (self.end_date is None or self.end_date > timezone.now())

    def __str__(self):
        return f"{self.title} ({self.get_payment_type_display()} - R{self.budget_or_rate})"


class Application(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', _('Pending')
        ACCEPTED = 'accepted', _('Accepted')
        REJECTED = 'rejection', _('Rejected')

    advert = models.ForeignKey(Advert, on_delete=models.CASCADE, related_name='applications')
    applicant = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='job_applications')
    full_name = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=20)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    applied_at = models.DateTimeField(auto_now_add=True)
    tags = models.ManyToManyField(Tag, blank=True, related_name='adverts')

    class Meta:
        unique_together = ('advert', 'applicant')

    def __str__(self):
        return f"{self.full_name} -> {self.advert.title}"    
    

class InterviewSlot(models.Model):
    advert = models.ForeignKey(Advert, on_delete=models.CASCADE, related_name='interview_slots')
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    is_booked = models.BooleanField(default=False)
    booked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='booked_interview_slots'
    )
    application = models.ForeignKey(
        Application, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='interview_slot'
    )
    created_at = models.DateTimeField(auto_now_add=True)



    class Meta:
        ordering = ['start_time']

    def __str__(self):
        status = _("Booked") if self.is_booked else _("Available")
        return f"{self.advert.title} — {self.start_time:%d %b %Y %H:%M} ({status})"