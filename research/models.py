from django.conf import settings
from django.db import models
from tags.models import Tag


class ResearchTopic(models.Model):
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='research_topics',
    )
    title = models.CharField(max_length=200)
    description = models.TextField()
    link = models.URLField(blank=True, help_text="Optional reference link")
    video = models.FileField(upload_to='research_videos/', blank=True, null=True)
    image = models.ImageField(upload_to='research_images/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    tags = models.ManyToManyField(Tag, blank=True, related_name='research_topics')
    
    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class Comment(models.Model):
    topic = models.ForeignKey(ResearchTopic, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='research_comments',
    )
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f'{self.author} on {self.topic.title}'