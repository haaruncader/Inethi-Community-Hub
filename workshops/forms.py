from django import forms
from django.utils.translation import gettext_lazy as _
from .models import Workshop


class WorkshopForm(forms.ModelForm):
    class Meta:
        model = Workshop
        fields = ('title', 'description', 'format', 'location', 'online_link',
                  'start_time', 'end_time', 'capacity')
        widgets = {
            'start_time': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'end_time': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        format_choice = cleaned_data.get('format')
        location = cleaned_data.get('location')
        online_link = cleaned_data.get('online_link')

        if format_choice == Workshop.Format.IN_PERSON and not location:
            self.add_error('location', _('Location is required for in-person workshops.'))
        if format_choice == Workshop.Format.ONLINE and not online_link:
            self.add_error('online_link', _('A link is required for online workshops.'))

        return cleaned_data