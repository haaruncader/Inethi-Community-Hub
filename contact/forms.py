from django import forms
from .models import ContactInfo


class ContactInfoForm(forms.ModelForm):
    class Meta:
        model = ContactInfo
        fields = ('name', 'role', 'email', 'phone_number', 'address', 'additional_info', 'order')