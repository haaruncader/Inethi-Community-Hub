from django import forms
from .models import Advert
from .models import Application
from .models import InterviewSlot

class AdvertForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if isinstance(field.widget, (forms.Select,)):
                field.widget.attrs.setdefault('class', 'form-select')
            else:
                field.widget.attrs.setdefault('class', 'form-control')


    def clean_skills_needed(self):
        value = self.cleaned_data['skills_needed']
        word_count = len(value.split())
        comma_count = value.count(',')
        
        if word_count > 8 and comma_count == 0:
            raise forms.ValidationError(
                "Please list skills separated by commas (e.g. Painting, Gardening) rather than a full sentence."
            )
        return value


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
            'skills_needed'
        ]
        widgets = {
            'summary': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Describe the task or role...'}),
            'skills_needed': forms.TextInput(attrs={'placeholder': 'e.g. Python, MySQL, Design'}),
            'duration': forms.TextInput(attrs={'placeholder': 'e.g. 2 weeks, 1-3 months'}),
            'budget_or_rate': forms.NumberInput(attrs={'placeholder': 'Amount in ZAR', 'min': 0, 'step': 1}),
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
            'full_name': forms.TextInput(attrs={'placeholder': 'Full Name'}),
            'phone_number': forms.TextInput(attrs={'placeholder': '082 123 4567'}),
        }

class InterviewSlotForm(forms.ModelForm):
    class Meta:
        model = InterviewSlot
        fields = ('start_time', 'end_time')
        widgets = {'start_time': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
                   'end_time': forms.DateTimeInput(attrs={'type': 'datetime-local'}),}
                