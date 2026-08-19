from django.contrib import admin
from .models import Advert, Application

@admin.register(Advert)
class AdvertAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'payment_type', 'budget_or_rate', 'experience_level', 'created_at')
    list_filter = ('experience_level', 'payment_type', 'project_type')
    search_fields = ('title', 'skills_needed', 'summary')


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('advert', 'full_name', 'phone_number', 'applied_at')
    list_filter = ('applied_at',)
    search_fields = ('full_name', 'phone_number', 'advert__title')