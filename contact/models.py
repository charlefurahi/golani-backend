from django.db import models


class ContactMessage(models.Model):
    STATUS_CHOICES = [('new', 'New'), ('read', 'Read'), ('replied', 'Replied'), ('archived', 'Archived')]
    SUBJECT_CHOICES = [
        ('general', 'General Enquiry'),
        ('prayer', 'Prayer Request'),
        ('membership', 'Membership'),
        ('volunteer', 'Volunteer'),
        ('events', 'Events'),
        ('donations', 'Donations'),
        ('pastoral', 'Pastoral Care'),
        ('other', 'Other'),
    ]

    name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    subject = models.CharField(max_length=30, choices=SUBJECT_CHOICES, default='general')
    message = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    replied_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True, help_text='Internal staff notes')

    class Meta:
        ordering = ['-created_at']

    def __str__(self): return f"{self.name} – {self.get_subject_display()}"
