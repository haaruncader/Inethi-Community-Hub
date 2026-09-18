from django.contrib import admin
from .models import Survey


@admin.register(Survey)
class SurveyAdmin(admin.ModelAdmin):
    list_display = ('title', 'researcher', 'topic', 'is_active', 'closing_date', 'created_at')
    list_filter = ('is_active', 'topic')
    search_fields = ('title', 'description', 'topic', 'researcher__email')
