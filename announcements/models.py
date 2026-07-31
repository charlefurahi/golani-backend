from django.db import models
from django.conf import settings


class Announcement(models.Model):
    PRIORITY_CHOICES = [('low', 'Low'), ('normal', 'Normal'), ('high', 'High'), ('urgent', 'Urgent')]

    title = models.CharField(max_length=255)
    content = models.TextField(blank=True)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='normal')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    banner = models.ImageField(upload_to='announcements/banners/', null=True, blank=True)
    pdf_file = models.FileField(upload_to='announcements/pdfs/', null=True, blank=True,
                                 help_text="Upload a PDF document for this announcement")
    announcement_date = models.DateField(null=True, blank=True,
                                         help_text="Date shown on the announcement card")
    is_published = models.BooleanField(default=True)
    is_pinned = models.BooleanField(default=False)
    publish_date = models.DateTimeField(auto_now_add=True)
    expire_date = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-is_pinned', '-created_at']

    def __str__(self):
        return self.title
