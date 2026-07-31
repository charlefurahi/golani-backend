from rest_framework import serializers
from .models import ChurchLeader, LeaderInquiry


class ChurchLeaderSerializer(serializers.ModelSerializer):
    photo_url    = serializers.SerializerMethodField()
    display_role = serializers.ReadOnlyField()

    class Meta:
        model  = ChurchLeader
        fields = [
            'id', 'full_name', 'role', 'role_title', 'display_role',
            'bio', 'photo', 'photo_url',
            'email', 'phone', 'order', 'is_active',
        ]
        read_only_fields = ['display_role']

    def get_photo_url(self, obj):
        if not obj.photo:
            return None
        request = self.context.get('request')
        url = obj.photo.url
        if str(url).startswith('http'):
            return str(url)
        return request.build_absolute_uri(url) if request else url


class LeaderInquirySerializer(serializers.ModelSerializer):
    class Meta:
        model  = LeaderInquiry
        fields = ['id', 'name', 'email', 'phone', 'subject', 'message', 'created_at']
        read_only_fields = ['id', 'created_at']
