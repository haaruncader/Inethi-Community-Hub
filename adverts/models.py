from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator

class Advert(models.Model):
    EXPERIENCE_CHOICES = [
        ('BEGINNER', 'Beginner'),
        ('INTERMEDIATE', 'Intermediate'),
        ('EXPERT', 'Expert'),
    ]

    PAYMENT_CHOICES = [
        ('HOURLY', 'Hourly Rate'),
        ('FIXED', 'Fixed Price'),
    ]

    PROJECT_TYPE_CHOICES = [
        ('ONE_TIME', 'One-time project'),
        ('ONGOING', 'Ongoing project'),
    ]

    budget_or_rate = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        validators=[MinValueValidator(0)],
        help_text="Rate or price in ZAR"
    )

    # Job Provider Info
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='adverts')
    title = models.CharField(max_length=200)
    summary = models.TextField(help_text="Detailed job description")
    
    # Work Parameters
    duration = models.CharField(max_length=100, help_text="e.g., 1-3 months, Less than 1 month")
    experience_level = models.CharField(max_length=20, choices=EXPERIENCE_CHOICES, default='BEGINNER')
    
    # Pricing
    payment_type = models.CharField(max_length=10, choices=PAYMENT_CHOICES, default='FIXED')
    budget_or_rate = models.DecimalField(max_digits=10, decimal_places=2, help_text="Rate or price in ZAR")
    
    # Requirements & Categorization
    project_type = models.CharField(max_length=20, choices=PROJECT_TYPE_CHOICES, default='ONE_TIME')
    skills_needed = models.CharField(max_length=255, help_text="e.g. Python, Django, Graphic Design")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} ({self.get_payment_type_display()} - R{self.budget_or_rate})"


class Application(models.Model):
    advert = models.ForeignKey(Advert, on_delete=models.CASCADE, related_name='applications')
    applicant = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='job_applications')
    full_name = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=20)
    applied_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('advert', 'applicant')  # Stops duplicate applications

    def __str__(self):
        return f"{self.full_name} -> {self.advert.title}"    