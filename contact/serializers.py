from rest_framework import serializers
from .models import ContactMessage


class ContactMessageSerializer(serializers.ModelSerializer):
    # Accept first_name + last_name from frontend (maps to name field)
    first_name        = serializers.CharField(max_length=100, required=False, write_only=True, allow_blank=True)
    last_name         = serializers.CharField(max_length=100, required=False, write_only=True, allow_blank=True)
    is_prayer_request = serializers.BooleanField(required=False, write_only=True, default=False)

    class Meta:
        model = ContactMessage
        fields = [
            'id', 'name', 'email', 'phone', 'subject', 'message', 'created_at',
            'first_name', 'last_name', 'is_prayer_request',
        ]
        read_only_fields = ['id', 'created_at']
        extra_kwargs = {
            'name':    {'required': False, 'allow_blank': True},
            'subject': {'required': False},
        }

    def validate(self, data):
        first = data.pop('first_name', '').strip()
        last  = data.pop('last_name',  '').strip()
        if first and not data.get('name'):
            data['name'] = f"{first} {last}".strip()

        if data.pop('is_prayer_request', False):
            data['subject'] = 'prayer'
        elif not data.get('subject'):
            data['subject'] = 'general'

        valid = [c[0] for c in ContactMessage.SUBJECT_CHOICES]
        if data.get('subject') not in valid:
            data['subject'] = 'general'

        if not data.get('name'):
            raise serializers.ValidationError({'name': 'Name is required.'})
        if not data.get('message'):
            raise serializers.ValidationError({'message': 'Message is required.'})

        return data


class AdminContactMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactMessage
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'ip_address']
