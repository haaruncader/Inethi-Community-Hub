from django import forms
from .models import Advert

class AdvertForm(forms.ModelForm):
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
            'budget_or_rate': forms.NumberInput(attrs={'placeholder': 'Amount in ZAR'}),
        }