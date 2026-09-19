from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.utils.translation import gettext_lazy as _
from .models import User, ResearcherApplication
from django.conf import settings

class SignUpForm(UserCreationForm):
    class Meta:
        model = User
        fields = ('email',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'

class LoginForm(AuthenticationForm):
    username = forms.EmailField(label=_('Email'))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'

class ResearcherApplicationForm(forms.ModelForm):
    class Meta:
        model = ResearcherApplication
        fields = ('institution', 'institution_id', 'research_area', 'motivation')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'

class ResearcherSignUpForm(UserCreationForm):
    institution = forms.CharField(max_length=255)
    institution_id = forms.CharField(max_length=100, label="Institution ID", help_text="Staff/student ID number")
    research_area = forms.CharField(max_length=255)
    motivation = forms.CharField(widget=forms.Textarea(attrs={'rows': 4}))

    class Meta:
        model = User
        fields = ('email',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            existing_class = field.widget.attrs.get('class', '')
            field.widget.attrs['class'] = f"{existing_class} form-control".strip()    

class AdminSignUpForm(UserCreationForm):
    admin_code = forms.CharField(label="Admin Invite Code", widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ('email',)   # admin_code left out - it's a form-only field, not a model field

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            existing_class = field.widget.attrs.get('class', '')
            field.widget.attrs['class'] = f"{existing_class} form-control".strip()    

    def clean_admin_code(self):
        code = self.cleaned_data.get('admin_code')
        if code != settings.ADMIN_SIGNUP_CODE:
            raise forms.ValidationError("Invalid admin invite code.")
        return code