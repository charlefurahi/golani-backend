import os
from django.contrib import admin
from .models import Announcement


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    # ── List view — only date + title + pdf filename ──────────────────────
    list_display  = ['announcement_date', 'title', 'pdf_filename']
    list_filter   = ['is_pinned', 'is_published']
    search_fields = ['title']
    readonly_fields = ['publish_date', 'created_at', 'updated_at']
    ordering = ['-is_pinned', '-announcement_date', '-created_at']

    # ── Form layout ─────────────────────────────────────────────────────
    fieldsets = (
        ('Announcement', {
            'fields': ('title', 'announcement_date', 'pdf_file'),
        }),
        ('Publishing', {
            'fields': ('is_published', 'is_pinned'),
            'classes': ('collapse',),
        }),
    )

    # ── Custom column: just the PDF filename (no path, no icon clutter) ──
    @admin.display(description='PDF File')
    def pdf_filename(self, obj):
        if not obj.pdf_file:
            return '—'
        return os.path.basename(obj.pdf_file.name)
