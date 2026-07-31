from rest_framework import serializers
from .models import Album, AlbumCategory, Photo


class AlbumCategorySerializer(serializers.ModelSerializer):
    album_count = serializers.SerializerMethodField()

    class Meta:
        model = AlbumCategory
        fields = ['id', 'name', 'slug', 'description', 'album_count']

    def get_album_count(self, obj):
        return obj.albums.filter(is_published=True).count()


class PhotoSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = Photo
        fields = ['id', 'album', 'image', 'image_url', 'caption', 'taken_at', 'uploaded_at', 'order']
        read_only_fields = ['uploaded_at']

    def get_image_url(self, obj):
        request = self.context.get('request')
        if not obj.image:
            return None
        try:
            url = obj.image.url
        except ValueError:
            return None
        if str(url).startswith('http'):
            return str(url)
        if request:
            return request.build_absolute_uri(url)
        return url


class AlbumSerializer(serializers.ModelSerializer):
    photos = PhotoSerializer(many=True, read_only=True)
    photo_count = serializers.ReadOnlyField()
    cover_photo_url = serializers.SerializerMethodField()
    category = AlbumCategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=AlbumCategory.objects.all(), source='category',
        write_only=True, required=False, allow_null=True
    )

    class Meta:
        model = Album
        fields = [
            'id', 'title', 'description', 'category', 'category_id',
            'cover_photo', 'cover_photo_url', 'event_date',
            'is_published', 'photo_count', 'photos', 'created_at', 'updated_at',
        ]
        read_only_fields = ['created_at', 'updated_at']

    def get_cover_photo_url(self, obj):
        request = self.context.get('request')
        if not obj.cover_photo:
            return None
        try:
            url = obj.cover_photo.url
        except ValueError:
            return None
        if str(url).startswith('http'):
            return str(url)
        if request:
            return request.build_absolute_uri(url)
        return url


class AlbumListSerializer(serializers.ModelSerializer):
    photo_count = serializers.ReadOnlyField()
    cover_photo_url = serializers.SerializerMethodField()
    category = AlbumCategorySerializer(read_only=True)

    class Meta:
        model = Album
        fields = [
            'id', 'title', 'description', 'category',
            'cover_photo', 'cover_photo_url', 'event_date',
            'is_published', 'photo_count', 'created_at',
        ]

    def get_cover_photo_url(self, obj):
        request = self.context.get('request')
        if not obj.cover_photo:
            return None
        try:
            url = obj.cover_photo.url
        except ValueError:
            return None
        if str(url).startswith('http'):
            return str(url)
        if request:
            return request.build_absolute_uri(url)
        return url
