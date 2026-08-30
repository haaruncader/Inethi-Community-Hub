from django.db import models


class ContactInfo(models.Model):
    name = models.CharField(max_length=200, help_text="e.g. 'General Inquiries', 'Technical Support', a person's name")
    role = models.CharField(max_length=200, blank=True, help_text="e.g. 'Project Lead', 'Support Team'")
    email = models.EmailField(blank=True)
    phone_number = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    additional_info = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0, help_text="Lower numbers appear first")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', 'name']

    def __str__(self):
        return self.name