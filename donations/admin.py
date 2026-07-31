from django.contrib import admin
from .models import DonationCampaign, Donation


@admin.register(DonationCampaign)
class DonationCampaignAdmin(admin.ModelAdmin):
    list_display = ['title', 'goal_amount', 'total_raised', 'donor_count', 'is_active', 'is_default']
    list_editable = ['is_active', 'is_default']


@admin.register(Donation)
class DonationAdmin(admin.ModelAdmin):
    list_display = ['__str__', 'campaign', 'payment_method', 'status', 'created_at']
    list_filter = ['status', 'payment_method', 'campaign']
    search_fields = ['first_name', 'last_name', 'email', 'transaction_id']
    readonly_fields = ['id', 'created_at', 'updated_at']
