"""
leadership/models.py – GolaniSDA Church

Church leadership model: Pastor, Elders, Treasurer, Secretary, and other leaders.
Each leader has a role, bio, photo, and display order.

LeaderInquiry stores contact messages sent to church leaders via the website.
"""
from django.db import models


class ChurchLeader(models.Model):
    ROLE_CHOICES = [
        ('pastor',         'Pastor'),
        ('elder',          'Elder'),
        ('treasurer',      'Treasurer'),
        ('secretary',      'Secretary'),
        ('deacon',         'Deacon'),
        ('deaconess',      'Deaconess'),
        ('head_deacon',    'Head Deacon'),
        ('youth_leader',   'Youth Leader'),
        ('women_ministry', 'Women Ministry Leader'),
        ('other',          'Other'),
    ]

    full_name  = models.CharField(max_length=200)
    role       = models.CharField(max_length=30, choices=ROLE_CHOICES, default='elder')
    role_title = models.CharField(
        max_length=150, blank=True,
        help_text='Custom title override, e.g. "Associate Pastor" or "1st Elder"'
    )
    bio   = models.TextField(blank=True, help_text='Brief description / testimony')
    photo = models.ImageField(upload_to='leadership/', null=True, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    order = models.PositiveSmallIntegerField(
        default=0,
        help_text='Lower number = shown first. Pastor should be 0 or 1.'
    )
    is_active = models.BooleanField(default=True, help_text='Uncheck to hide from website')

    class Meta:
        ordering     = ['order', 'role', 'full_name']
        verbose_name = 'Church Leader'
        verbose_name_plural = 'Church Leaders'

    def __str__(self):
        return f'{self.display_role} – {self.full_name}'

    @property
    def display_role(self):
        return self.role_title or self.get_role_display()


class LeaderInquiry(models.Model):
    """Stores contact/inquiry messages submitted by website visitors."""
    name       = models.CharField(max_length=200)
    email      = models.EmailField()
    phone      = models.CharField(max_length=30, blank=True)
    subject    = models.CharField(max_length=300)
    message    = models.TextField()
    is_read    = models.BooleanField(default=False, help_text='Mark when admin has read')
    replied    = models.BooleanField(default=False, help_text='Mark when admin has replied')
    admin_notes = models.TextField(blank=True, help_text='Internal notes (not sent to sender)')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering     = ['-created_at']
        verbose_name = 'Leader Inquiry'
        verbose_name_plural = 'Leader Inquiries'

    def __str__(self):
        return f'{self.name} — {self.subject[:60]}'
