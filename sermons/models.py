"""
sermons/models.py  –  GolaniSDA Church

Note on design: Sermon.category is a CharField with choices (not a FK to
SermonCategory). SermonCategory is a separate standalone model. The serializer
get_sermon_count methods have been updated to account for this correctly.
"""
from django.db import models
from django.utils.text import slugify


class SermonCategory(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = "Sermon Categories"
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Speaker(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    title = models.CharField(max_length=100, blank=True, help_text="e.g. Pastor, Elder")
    bio = models.TextField(blank=True)
    photo = models.ImageField(upload_to="speakers/", null=True, blank=True)
    email = models.EmailField(blank=True)

    class Meta:
        ordering = ["last_name", "first_name"]

    def __str__(self):
        return f"{self.title} {self.first_name} {self.last_name}".strip()

    @property
    def full_name(self):
        parts = [self.first_name, self.last_name]
        if self.title:
            parts.insert(0, self.title)
        return " ".join(p for p in parts if p).strip()


class Sermon(models.Model):
    CATEGORY_CHOICES = [
        ("faith", "Faith"),
        ("prayer", "Prayer"),
        ("salvation", "Salvation"),
        ("holiness", "Holiness"),
        ("family", "Family"),
        ("prophecy", "Prophecy"),
        ("worship", "Worship"),
        ("general", "General"),
    ]

    title = models.CharField(max_length=255)
    slug = models.SlugField(unique=True, blank=True)
    speaker = models.CharField(max_length=200, blank=True)
    scripture = models.CharField(max_length=200, blank=True, help_text="e.g. John 3:16")
    preach_date = models.DateField()
    description = models.TextField(blank=True)
    audio_file = models.FileField(upload_to="sermons/audio/", null=True, blank=True)
    duration = models.CharField(max_length=20, blank=True, help_text='e.g. "49:22"')
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default="general")
    is_featured = models.BooleanField(default=False)
    views_count = models.IntegerField(default=0)

    # Extended media
    video_url = models.URLField(blank=True, help_text="YouTube/Vimeo URL")
    thumbnail = models.ImageField(upload_to="sermons/thumbnails/", null=True, blank=True)
    notes_pdf = models.FileField(upload_to="sermons/notes/", null=True, blank=True)
    is_published = models.BooleanField(default=True)
    tags = models.CharField(max_length=500, blank=True, help_text="Comma-separated tags")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-preach_date"]

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)
            slug = base
            n = 1
            while Sermon.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base}-{n}"
                n += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title
