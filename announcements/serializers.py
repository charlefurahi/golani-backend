from rest_framework import serializers
from .models import Announcement


class AnnouncementSerializer(serializers.ModelSerializer):
    # Avoid importing UserSerializer from accounts — cross-app imports
    # can cause startup errors that silently kill the whole endpoint.
    # A simple method field is safer and sufficient for the frontend.
    author_name  = serializers.SerializerMethodField()
    banner_url   = serializers.SerializerMethodField()
    pdf_file_url = serializers.SerializerMethodField()

    class Meta:
        model = Announcement
        fields = [
            'id', 'title', 'content', 'priority',
            'author_name',
            'banner', 'banner_url',
            'pdf_file', 'pdf_file_url',
            'announcement_date',
            'is_published', 'is_pinned',
            'publish_date', 'expire_date',
            'created_at', 'updated_at',
        ]
        read_only_fields = [
            'publish_date', 'created_at', 'updated_at', 'is_published',
        ]

    def _absolute(self, file_field):
        if not file_field:
            return None
        try:
            url = file_field.url
        except ValueError:
            return None
        if str(url).startswith('http'):
            return str(url)
        request = self.context.get('request')
        return request.build_absolute_uri(url) if request else url

    def get_author_name(self, obj):
        if not obj.author:
            return None
        return obj.author.get_full_name() or obj.author.email

    def get_banner_url(self, obj):
        return self._absolute(obj.banner)

    def get_pdf_file_url(self, obj):
        return self._absolute(obj.pdf_file)

    # No create() here — perform_create in views.py sets author via
    # serializer.save(author=request.user). A duplicate causes:
    # TypeError: got multiple values for keyword argument 'author'
