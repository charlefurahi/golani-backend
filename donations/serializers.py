from rest_framework import serializers
from .models import DonationCampaign, Donation


class DonationCampaignSerializer(serializers.ModelSerializer):
    total_raised = serializers.ReadOnlyField()
    donor_count  = serializers.ReadOnlyField()

    # Aliases used by the frontend
    raised   = serializers.ReadOnlyField(source='total_raised')
    goal     = serializers.DecimalField(source='goal_amount', max_digits=12, decimal_places=2, read_only=True)
    category = serializers.SerializerMethodField()
    banner_url = serializers.SerializerMethodField()

    class Meta:
        model = DonationCampaign
        fields = [
            'id', 'title', 'description',
            'goal_amount', 'goal',          # goal_amount = raw, goal = alias
            'currency', 'banner', 'banner_url',
            'is_active', 'is_default',
            'start_date', 'end_date',
            'total_raised', 'raised',       # total_raised = raw, raised = alias
            'donor_count', 'category',
            'created_at',
        ]

    def get_category(self, obj):
        """Return a simple category string based on title keywords."""
        title = (obj.title or '').lower()
        if any(w in title for w in ['build', 'construct', 'infrastructure', 'facility']):
            return 'Infrastructure'
        if any(w in title for w in ['school', 'educat', 'scholar', 'learn']):
            return 'Education'
        if any(w in title for w in ['tithe', 'budget', 'offering']):
            return 'Tithe & Offering'
        return 'Outreach'

    def get_banner_url(self, obj):
        if not obj.banner:
            return None
        request = self.context.get('request')
        try:
            url = obj.banner.url
        except ValueError:
            return None
        if str(url).startswith('http'):
            return str(url)
        return request.build_absolute_uri(url) if request else url


class DonationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Donation
        fields = [
            'id', 'campaign', 'first_name', 'last_name', 'email', 'phone',
            'is_anonymous', 'amount', 'currency', 'payment_method',
            'status', 'message', 'created_at',
        ]
        read_only_fields = ['id', 'status', 'created_at']


class GiveSerializer(serializers.Serializer):
    campaign_id    = serializers.PrimaryKeyRelatedField(
        queryset=DonationCampaign.objects.filter(is_active=True),
        required=False, allow_null=True,
    )
    # Also accept `campaign` key (frontend sends campaign=<id>)
    campaign       = serializers.PrimaryKeyRelatedField(
        queryset=DonationCampaign.objects.filter(is_active=True),
        required=False, allow_null=True,
    )
    first_name     = serializers.CharField(max_length=100)
    last_name      = serializers.CharField(max_length=100, required=False, allow_blank=True, default='')
    email          = serializers.EmailField()
    phone          = serializers.CharField(max_length=20, required=False, allow_blank=True)
    amount         = serializers.DecimalField(max_digits=12, decimal_places=2, min_value=1)
    currency       = serializers.CharField(max_length=3, default='TZS')
    payment_method = serializers.ChoiceField(
        choices=['stripe', 'mpesa', 'bank_transfer', 'cash', 'other', 'card', 'bank'],
        default='mpesa',
    )
    is_anonymous   = serializers.BooleanField(default=False)
    message        = serializers.CharField(required=False, allow_blank=True)
    stripe_token   = serializers.CharField(required=False, allow_blank=True)

    def validate(self, data):
        # Normalize: if `campaign` set but `campaign_id` not, copy it over
        if data.get('campaign') and not data.get('campaign_id'):
            data['campaign_id'] = data['campaign']
        # Normalize payment methods from frontend
        method_map = {'card': 'stripe', 'bank': 'bank_transfer'}
        if data.get('payment_method') in method_map:
            data['payment_method'] = method_map[data['payment_method']]
        return data
