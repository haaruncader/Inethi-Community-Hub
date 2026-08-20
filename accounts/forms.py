from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User, ResearcherApplication

class SignUpForm(UserCreationForm):
    class Meta:
        model = User
        fields = ('email',)


class LoginForm(AuthenticationForm):
    username = forms.EmailField(label='Email')

class ResearcherApplicationForm(forms.ModelForm):
    class Meta:
        model = ResearcherApplication
        fields =('institution', 'research_area', 'motivation')
        