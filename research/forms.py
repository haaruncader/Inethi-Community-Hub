from django import forms
from .models import ResearchTopic, Comment


class ResearchTopicForm(forms.ModelForm):
    class Meta:
        model = ResearchTopic
        fields = ('title', 'description', 'link', 'video', 'image')


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ('body',)
        widgets = {
            'body': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Add a comment...'}),
        }

