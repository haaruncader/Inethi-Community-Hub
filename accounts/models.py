from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.conf import settings
from django.utils.translation import gettext_lazy as _

class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError(_("email is required"))
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)            
        user.save()
        return user
                                                                    
    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault('role', 'admin')
        return self.create_user(email, password, **extra_fields)
                                                                                                                    
class User(AbstractUser):
    class Role(models.TextChoices):
        USER = 'user', _('User')
        RESEARCHER = 'researcher', _('Researcher')
        ADMIN = 'admin', _('Admin')

    username = None
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.USER)  
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []
    objects = UserManager()

    def __str__(self):
        return self.email
    
    @property
    def is_researcher(self):
        return self.role == self.Role.RESEARCHER

class ResearcherApplication(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', _('Pending')
        APPROVED = 'approved', _('Approved')
        REJECTED = 'rejected', _('Rejected')

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='researcher_applications')
    institution = models.CharField(max_length=255)
    institution_id = models.CharField(max_length=100, help_text="Staff/student ID number for verification")
    research_area = models.CharField(max_length=255)
    motivation = models.TextField(help_text=_("Why do you want to become a researcher?"))
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    submitted_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='reviewed_applications'
    )

    def __str__(self):
        return f"{self.user.email} — {self.status}"