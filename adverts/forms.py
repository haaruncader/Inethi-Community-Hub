from django import forms
from django.utils.translation import gettext_lazy as _
from .models import Advert, Application, InterviewSlot
from tags.utils import parse_and_get_tags


class AdvertForm(forms.ModelForm):
    tags_input = forms.CharField(
        required=False,
        label=_("Tags"),
        help_text=_("Comma-separated, e.g. Python, Design, Remote"),
        widget=forms.TextInput(attrs={'placeholder': _('Python, Design, Remote')}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if isinstance(field.widget, (forms.Select,)):
                field.widget.attrs.setdefault('class', 'form-select')
            else:
                field.widget.attrs.setdefault('class', 'form-control')

        # Pre-fill tags_input when editing an existing advert
        if self.instance.pk and hasattr(self.instance, 'tags'):
            self.fields['tags_input'].initial = ', '.join(t.name for t in self.instance.tags.all())

    def clean_skills_needed(self):
        value = self.cleaned_data['skills_needed']
        word_count = len(value.split())
        comma_count = value.count(',')
        if word_count > 8 and comma_count == 0:
            raise forms.ValidationError(
                _("Please list skills separated by commas (e.g. Painting, Gardening) rather than a full sentence.")
            )
        return value

    def save(self, commit=True):
        instance = super().save(commit=commit)
        if commit and hasattr(instance, 'tags'):
            instance.tags.set(parse_and_get_tags(self.cleaned_data.get('tags_input', '')))
        return instance

    class Meta:
        model = Advert
        fields = [
            'title',
            'summary',
            'duration',
            'experience_level',
            'payment_type',
            'budget_or_rate',
            'project_type',
            'skills_needed',
        ]
        widgets = {
            'summary': forms.Textarea(attrs={'rows': 4, 'placeholder': _('Describe the task or role...')}),
            'skills_needed': forms.TextInput(attrs={'placeholder': _('e.g. Python, MySQL, Design')}),
            'duration': forms.TextInput(attrs={'placeholder': _('e.g. 2 weeks, 1-3 months')}),
            'end_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'budget_or_rate': forms.NumberInput(attrs={'placeholder': _('Amount in ZAR'), 'min': 0, 'step': 1}),
        }


class ApplicationForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            field.widget.attrs.setdefault('class', 'form-control')

    class Meta:
        model = Application
        fields = ['full_name', 'phone_number']
        widgets = {
            'full_name': forms.TextInput(attrs={'placeholder': _('Full Name')}),
            'phone_number': forms.TextInput(attrs={'placeholder': _('082 123 4567')}),
        }


class InterviewSlotForm(forms.ModelForm):
    class Meta:
        model = InterviewSlot
        fields = ('start_time', 'end_time')
        widgets = {
            'start_time': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'end_time': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }