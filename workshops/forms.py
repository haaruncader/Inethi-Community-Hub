from django import forms
from django.utils.translation import gettext_lazy as _
from .models import Workshop


class WorkshopForm(forms.ModelForm):
    class Meta:
        model = Workshop
        fields = ('title', 'description', 'format', 'location', 'online_link',
                  'start_time', 'end_time', 'capacity')
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'format': forms.Select(attrs={'class': 'form-select'}),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
            'online_link': forms.URLInput(attrs={'class': 'form-control'}),
            'start_time': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'end_time': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'capacity': forms.NumberInput(attrs={'class': 'form-control'}),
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