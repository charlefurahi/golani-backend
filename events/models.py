"""
events/models.py – GolaniSDA Church (SAFE VERSION)
Fixes migration issues + improves reliability
"""

from django.db import models
from django.utils.text import slugify
from django.utils import timezone


# ─────────────────────────────────────────────────────────────
# CATEGORY
# ─────────────────────────────────────────────────────────────
class EventCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True, blank=True)
    color = models.CharField(
        max_length=20,
        blank=True,
        default="#1f3c5a",  # default to your poster blue
        help_text="Hex color, e.g. #C9A84C"
    )

    class Meta:
        verbose_name_plural = "Event Categories"
        ordering = ['name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


# ─────────────────────────────────────────────────────────────
# EVENT
# ─────────────────────────────────────────────────────────────
class Event(models.Model):

    STATUS_CHOICES = [
        ('upcoming', 'Upcoming'),
        ('ongoing', 'Ongoing'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    # ── Core ─────────────────────────────────────────────
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)

    subtitle = models.CharField(
        max_length=200,
        blank=True,
        default="",  # prevents migration issues
        help_text='Short type label, e.g. "Ibada ya Maombi"'
    )

    description = models.TextField(blank=True, default="")
    short_description = models.CharField(max_length=300, blank=True, default="")

    category = models.ForeignKey(
        EventCategory,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='events'
    )

    # ── Speaker / Poster ─────────────────────────────
    speaker_name = models.CharField(max_length=200, blank=True, default="")
    speaker_image = models.ImageField(
        upload_to='events/speakers/',
        blank=True,
        null=True
    )

    bible_verse = models.CharField(max_length=200, blank=True, default="")
    theme_color = models.CharField(
        max_length=20,
        blank=True,
        default="#1f3c5a"
    )

    # ── Scheduling ───────────────────────────────────
    start_date = models.DateTimeField()
    end_date = models.DateTimeField(null=True, blank=True)

    # ── Location ─────────────────────────────────────
    location = models.CharField(max_length=300, blank=True, default="")
    location_url = models.URLField(blank=True, default="")

    is_online = models.BooleanField(default=False)
    online_url = models.URLField(blank=True, default="")

    # ── Images ───────────────────────────────────────
    banner = models.ImageField(upload_to='events/banners/', blank=True, null=True)
    thumbnail = models.ImageField(upload_to='events/thumbnails/', blank=True, null=True)

    # ── Contact ──────────────────────────────────────
    organizer = models.CharField(max_length=200, blank=True, default="")
    contact_email = models.EmailField(blank=True, default="")
    contact_phone = models.CharField(max_length=30, blank=True, default="")

    # ── RSVP ─────────────────────────────────────────
    max_attendees = models.PositiveIntegerField(null=True, blank=True)
    rsvp_required = models.BooleanField(default=False)
    rsvp_deadline = models.DateTimeField(null=True, blank=True)

    # ── Flags ────────────────────────────────────────
    is_featured = models.BooleanField(default=False)
    is_published = models.BooleanField(default=True)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='upcoming'
    )

    # ── Audit ────────────────────────────────────────
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['start_date']

    # ─────────────────────────────────────────────
    # AUTO LOGIC
    # ─────────────────────────────────────────────
    def update_status(self):
        """Automatically determine event status"""
        now = timezone.now()

        if self.status == 'cancelled':
            return

        if self.start_date > now:
            self.status = 'upcoming'
        elif self.end_date and self.start_date <= now <= self.end_date:
            self.status = 'ongoing'
        elif self.end_date and now > self.end_date:
            self.status = 'completed'
        else:
            self.status = 'ongoing'

    def save(self, *args, **kwargs):
        # Auto slug
        if not self.slug:
            base = slugify(self.title)
            slug = base
            n = 1
            while Event.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base}-{n}"
                n += 1
            self.slug = slug

        # Auto status
        self.update_status()

        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

    # ── Computed ────────────────────────────────────
    @property
    def rsvp_count(self):
        return self.rsvps.filter(status='confirmed').count()

    @property
    def spots_left(self):
        if self.max_attendees is None:
            return None
        return max(self.max_attendees - self.rsvp_count, 0)


# ─────────────────────────────────────────────────────────────
# RSVP
# ─────────────────────────────────────────────────────────────
class EventRSVP(models.Model):

    STATUS_CHOICES = [
        ('confirmed', 'Confirmed'),
        ('waitlist', 'Waitlist'),
        ('cancelled', 'Cancelled'),
    ]

    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name='rsvps'
    )

    user = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='event_rsvps'
    )

    name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=30, blank=True, default="")
    guests = models.PositiveSmallIntegerField(default=0)
    notes = models.TextField(blank=True, default="")

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='confirmed'
    )

    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('event', 'email')
        ordering = ['-registered_at']

    def __str__(self):
        return f"{self.name} → {self.event.title}"