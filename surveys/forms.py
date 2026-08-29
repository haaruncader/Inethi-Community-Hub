from django import forms
from django.utils.translation import gettext_lazy as _
from .models import Survey


class SurveyForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault('class', 'form-control')

        self.fields['is_active'].widget.attrs['class'] = 'form-check-input'
        self.fields['is_active'].widget.attrs['role'] = 'switch'

    class Meta:
        model = Survey
        fields = [
            'title', 'description', 'topic', 'estimated_minutes',
            'participant_limit', 'closing_date', 'is_active',
        ]
        widgets = {
            'description': forms.Textarea(attrs={
                'rows': 6,
                'placeholder': _('Explain what the survey is about and what participants will be asked to do.'),
            }),
            'topic': forms.TextInput(attrs={'placeholder': _('e.g. Education, Technology, Health')}),
            'estimated_minutes': forms.NumberInput(attrs={'min': 1, 'placeholder': '10'}),
            'participant_limit': forms.NumberInput(attrs={'min': 1, 'placeholder': _('Leave blank for unlimited participants')}),
            'closing_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }