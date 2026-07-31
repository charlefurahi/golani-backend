from django.contrib import admin
from .models import ChurchLeader, LeaderInquiry


@admin.register(ChurchLeader)
class ChurchLeaderAdmin(admin.ModelAdmin):
    list_display  = ['full_name', 'display_role', 'email', 'phone', 'order', 'is_active']
    list_editable = ['order', 'is_active']
    list_filter   = ['role', 'is_active']
    search_fields = ['full_name', 'role_title', 'email']
    ordering      = ['order', 'role', 'full_name']
    readonly_fields = ['display_role']
    fieldsets = (
        ('Identity', {
            'fields': ('full_name', 'role', 'role_title', 'display_role', 'photo')
        }),
        ('Details', {
            'fields': ('bio', 'email', 'phone')
        }),
        ('Display Settings', {
            'fields': ('order', 'is_active')
        }),
    )


@admin.register(LeaderInquiry)
class LeaderInquiryAdmin(admin.ModelAdmin):
    list_display  = ['name', 'email', 'subject', 'is_read', 'replied', 'created_at']
    list_filter   = ['is_read', 'replied', 'created_at']
    list_editable = ['is_read', 'replied']
    search_fields = ['name', 'email', 'subject', 'message']
    ordering      = ['-created_at']
    readonly_fields = ['name', 'email', 'phone', 'subject', 'message', 'created_at']
    fieldsets = (
        ('Inquiry Details', {
            'fields': ('name', 'email', 'phone', 'subject', 'message', 'created_at')
        }),
        ('Admin Actions', {
            'fields': ('is_read', 'replied', 'admin_notes')
        }),
    )

    def has_add_permission(self, request):
        return False  # Inquiries come from the frontend only
