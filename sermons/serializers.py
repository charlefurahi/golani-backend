"""
sermons/serializers.py  –  GolaniSDA Church

FIXES:
  1. SermonCategorySerializer.get_sermon_count — was calling obj.sermons which
     does not exist: Sermon.category is a CharField, not a FK to SermonCategory.
     Fixed to query Sermon.objects filtered by category value matching the slug.

  2. SpeakerSerializer.get_sermon_count — was calling obj.sermons which does
     not exist: Sermon.speaker is a CharField, not a FK to Speaker.
     Fixed to query Sermon.objects filtered by speaker name.

  3. SermonSerializer._absolute — hardened None handling.
"""
from rest_framework import serializers
from .models import Sermon, SermonCategory, Speaker


class SermonCategorySerializer(serializers.ModelSerializer):
    sermon_count = serializers.SerializerMethodField()

    class Meta:
        model = SermonCategory
        fields = ["id", "name", "slug", "description", "sermon_count"]

    def get_sermon_count(self, obj):
        # FIX: Sermon.category is a CharField (not FK), so obj.sermons doesn't
        # exist as a reverse relation. Query by matching the slug value instead.
        return Sermon.objects.filter(
            is_published=True,
            category__iexact=obj.slug,
        ).count()


class SpeakerSerializer(serializers.ModelSerializer):
    full_name = serializers.ReadOnlyField()
    sermon_count = serializers.SerializerMethodField()

    class Meta:
        model = Speaker
        fields = [
            "id", "first_name", "last_name", "full_name",
            "title", "bio", "photo", "email", "sermon_count",
        ]

    def get_sermon_count(self, obj):
        # FIX: Sermon.speaker is a CharField (not FK), so obj.sermons doesn't
        # exist as a reverse relation. Count by matching speaker name.
        return Sermon.objects.filter(
            is_published=True,
            speaker__icontains=obj.last_name,
        ).count()


class SermonSerializer(serializers.ModelSerializer):
    audio_file_url = serializers.SerializerMethodField()
    thumbnail_url = serializers.SerializerMethodField()
    notes_pdf_url = serializers.SerializerMethodField()
    category_display = serializers.CharField(source="get_category_display", read_only=True)
    # Alias: frontend uses both preach_date and sermon_date
    sermon_date = serializers.DateField(source="preach_date", read_only=True)

    class Meta:
        model = Sermon
        fields = [
            "id", "title", "slug", "speaker", "scripture",
            "preach_date", "sermon_date", "description",
            "audio_file", "audio_file_url",
            "duration", "category", "category_display",
            "is_featured", "views_count",
            "video_url", "thumbnail", "thumbnail_url",
            "notes_pdf", "notes_pdf_url",
            "is_published", "tags",
            "created_at", "updated_at",
        ]
        read_only_fields = ["slug", "views_count", "created_at", "updated_at"]

    def _absolute(self, request, file_field):
        """Return absolute URL for a FileField/ImageField, or None if empty."""
        if not file_field:
            return None
        try:
            url = file_field.url
        except ValueError:
            return None
        if not url:
            return None
        if str(url).startswith("http"):
            return str(url)
        if request:
            return request.build_absolute_uri(url)
        return url

    def get_audio_file_url(self, obj):
        return self._absolute(self.context.get("request"), obj.audio_file)

    def get_thumbnail_url(self, obj):
        return self._absolute(self.context.get("request"), obj.thumbnail)

    def get_notes_pdf_url(self, obj):
        return self._absolute(self.context.get("request"), obj.notes_pdf)
