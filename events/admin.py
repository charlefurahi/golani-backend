"""
events/admin.py  –  GolaniSDA Church
Simplified admin: fewer fields to fill in, single banner image,
no manual color or RSVP complexity.
"""
from django.contrib import admin
from django.utils.html import format_html
from .models import Event, EventCategory, EventRSVP


# ─────────────────────────────────────────────────────────────
# CATEGORY
# ─────────────────────────────────────────────────────────────
@admin.register(EventCategory)
class EventCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'color_preview')
    prepopulated_fields = {'slug': ('name',)}

    def color_preview(self, obj):
        if obj.color:
            return format_html(
                '<span style="display:inline-block;width:16px;height:16px;'
                'background:{};border-radius:3px;vertical-align:middle;'
                'border:1px solid #ccc;"></span> {}',
                obj.color, obj.color
            )
        return '—'
    color_preview.short_description = 'Color'


# ─────────────────────────────────────────────────────────────
# RSVP INLINE — read-only, shown inside the event
# ─────────────────────────────────────────────────────────────
class EventRSVPInline(admin.TabularInline):
    model = EventRSVP
    extra = 0
    readonly_fields = ('name', 'email', 'phone', 'guests', 'status', 'registered_at')
    can_delete = False
    show_change_link = False
    verbose_name = 'RSVP Registration'
    verbose_name_plural = 'RSVP Registrations (read-only)'


# ─────────────────────────────────────────────────────────────
# EVENT
# ─────────────────────────────────────────────────────────────
@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = (
        'title', 'category', 'start_date', 'status',
        'is_featured', 'is_published', 'rsvp_count', 'banner_preview',
    )
    list_filter  = ('status', 'is_featured', 'is_published', 'is_online', 'category')
    search_fields = ('title', 'subtitle', 'speaker_name', 'description', 'location')
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ('rsvp_count', 'spots_left', 'created_at', 'updated_at', 'banner_preview_large')
    date_hierarchy = 'start_date'
    inlines = [EventRSVPInline]

    # ── Simplified fieldsets — only what you actually need to fill in ──────
    fieldsets = (
        ('📋 Basic Info', {
            'fields': (
                'title', 'slug', 'subtitle', 'category',
                'is_featured', 'is_published', 'status',
            ),
            'description': 'The title, category and whether to publish/feature the event.',
        }),

        ('🖼️ Event Poster Image', {
            'fields': ('banner', 'banner_preview_large'),
            'description': (
                'Upload one image — this is used as both the event card poster '
                'and the detail banner. Best size: 1080 × 1350 px (portrait, 4:5 ratio). '
                'The frontend will crop it automatically.'
            ),
        }),

        ('🎙️ Speaker', {
            'fields': ('speaker_name', 'speaker_image', 'bible_verse'),
            'description': 'Speaker details shown on the poster card.',
        }),

        ('📝 Description', {
            'fields': ('short_description', 'description'),
            'description': 'short_description shows on the card preview; description shows on the detail page.',
        }),

        ('📅 Schedule', {
            'fields': ('start_date', 'end_date'),
        }),

        ('📍 Location', {
            'fields': ('location', 'location_url', 'is_online', 'online_url'),
        }),

        ('📞 Contact', {
            'fields': ('organizer', 'contact_email', 'contact_phone'),
            'classes': ('collapse',),
        }),

        ('🎟️ Capacity (optional)', {
            'fields': ('max_attendees', 'rsvp_count', 'spots_left'),
            'description': (
                'Set max_attendees only if you want to cap registration. '
                'Leave blank for unlimited. rsvp_count and spots_left are auto-calculated.'
            ),
            'classes': ('collapse',),
        }),

        ('🕐 Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )

    # ── List display helpers ───────────────────────────────────────────────
    def banner_preview(self, obj):
        """Small banner thumbnail for list view."""
        img = obj.banner or obj.thumbnail
        if img:
            try:
                return format_html(
                    '<img src="{}" style="width:56px;height:70px;object-fit:cover;'
                    'border-radius:6px;border:1px solid #e2e8f0;" />',
                    img.url
                )
            except Exception:
                pass
        return '—'
    banner_preview.short_description = 'Poster'

    def banner_preview_large(self, obj):
        """Large preview shown in the edit form under the upload field."""
        img = obj.banner or obj.thumbnail
        if img:
            try:
                return format_html(
                    '<img src="{}" style="max-width:270px;max-height:338px;'  # 4:5 preview
                    'object-fit:cover;border-radius:12px;'
                    'border:2px solid #e2e8f0;margin-top:8px;" />',
                    img.url
                )
            except Exception:
                pass
        return 'No image uploaded yet'
    banner_preview_large.short_description = 'Current Poster Preview (4:5)'

    def rsvp_count(self, obj):
        return obj.rsvp_count
    rsvp_count.short_description = 'RSVPs'


# ─────────────────────────────────────────────────────────────
# RSVP — standalone view (read-only records)
# ─────────────────────────────────────────────────────────────
@admin.register(EventRSVP)
class EventRSVPAdmin(admin.ModelAdmin):
    list_display  = ('name', 'email', 'phone', 'event', 'guests', 'status', 'registered_at')
    list_filter   = ('status', 'event')
    search_fields = ('name', 'email', 'phone')
    readonly_fields = ('registered_at',)
