from django.contrib import admin
from .models import Sermon, SermonCategory, Speaker


@admin.register(Sermon)
class SermonAdmin(admin.ModelAdmin):
    list_display = [
        'title', 'speaker', 'category', 'preach_date',
        'is_featured', 'is_published', 'views_count',
    ]
    list_filter = ['category', 'is_featured', 'is_published', 'preach_date']
    search_fields = ['title', 'speaker', 'scripture', 'description']
    prepopulated_fields = {'slug': ('title',)}
    list_editable = ['is_featured', 'is_published']
    ordering = ['-preach_date']
    fieldsets = (
        ('Sermon Details', {
            'fields': ('title', 'slug', 'speaker', 'scripture', 'preach_date', 'description', 'category'),
        }),
        ('Media', {
            'fields': ('audio_file', 'video_url', 'thumbnail', 'notes_pdf', 'duration'),
            'description': 'Upload audio/thumbnail/notes PDF or link a YouTube/Vimeo video.',
        }),
        ('Publishing', {
            'fields': ('is_published', 'is_featured', 'tags'),
        }),
    )


@admin.register(SermonCategory)
class SermonCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Speaker)
class SpeakerAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'title', 'email']
    search_fields = ['first_name', 'last_name', 'title']
