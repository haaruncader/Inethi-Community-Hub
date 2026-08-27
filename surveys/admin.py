from django.contrib import admin
from .models import Survey, SurveySignup


@admin.register(Survey)
class SurveyAdmin(admin.ModelAdmin):
    list_display = ('title', 'researcher', 'topic', 'is_active', 'created_at', 'closing_date')
    list_filter = ('is_active', 'topic')
    search_fields = ('title', 'description', 'researcher__email')


@admin.register(SurveySignup)
class SurveySignupAdmin(admin.ModelAdmin):
    list_display = ('survey', 'participant', 'signed_up_at')
    search_fields = ('survey__title', 'participant__email')
