"""
events/serializers.py  –  GolaniSDA Church
Adds: subtitle, bible_verse, speaker_name, speaker_image_url, theme_color
"""
from rest_framework import serializers
from .models import Event, EventCategory, EventRSVP


class EventCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = EventCategory
        fields = ['id', 'name', 'slug', 'color']


class EventSerializer(serializers.ModelSerializer):
    category = EventCategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=EventCategory.objects.all(),
        source='category',
        write_only=True,
        required=False,
        allow_null=True,
    )
    rsvp_count = serializers.ReadOnlyField()
    spots_left = serializers.ReadOnlyField()

    # Resolved absolute URLs — use these in <img src="...">
    banner_url       = serializers.SerializerMethodField()
    thumbnail_url    = serializers.SerializerMethodField()
    speaker_image_url = serializers.SerializerMethodField()

    class Meta:
        model = Event
        fields = [
            'id', 'title', 'slug',
            # Poster fields
            'subtitle', 'bible_verse', 'speaker_name', 'theme_color',
            # Raw upload fields
            'speaker_image',
            # Resolved absolute URL for speaker image
            'speaker_image_url',
            # Description
            'description', 'short_description',
            # Category
            'category', 'category_id',
            # Scheduling
            'start_date', 'end_date',
            # Location
            'location', 'location_url', 'is_online', 'online_url',
            # Raw image upload fields
            'banner', 'thumbnail',
            # Resolved absolute image URLs
            'banner_url', 'thumbnail_url',
            # Contact
            'organizer', 'contact_email', 'contact_phone',
            # Registration
            'max_attendees', 'rsvp_required', 'rsvp_deadline',
            # Flags
            'is_featured', 'is_published', 'status',
            # Computed
            'rsvp_count', 'spots_left',
            # Audit
            'created_at', 'updated_at',
        ]
        read_only_fields = ['slug', 'created_at', 'updated_at']

    def _build_url(self, obj, field_name):
        file_field = getattr(obj, field_name)
        if not file_field:
            return None
        request = self.context.get('request')
        url = file_field.url
        return request.build_absolute_uri(url) if request else url

    def get_banner_url(self, obj):
        return self._build_url(obj, 'banner')

    def get_thumbnail_url(self, obj):
        return self._build_url(obj, 'thumbnail')

    def get_speaker_image_url(self, obj):
        return self._build_url(obj, 'speaker_image')


class EventRSVPSerializer(serializers.ModelSerializer):
    class Meta:
        model = EventRSVP
        fields = ['id', 'name', 'email', 'phone', 'guests', 'notes', 'status', 'registered_at']
        read_only_fields = ['status', 'registered_at']