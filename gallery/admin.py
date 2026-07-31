from django.contrib import admin
from .models import Album, AlbumCategory, Photo


class PhotoInline(admin.TabularInline):
    model = Photo
    extra = 1
    readonly_fields = ['uploaded_at']
    fields = ['image', 'caption', 'order', 'uploaded_at']


@admin.register(AlbumCategory)
class AlbumCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Album)
class AlbumAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'event_date', 'photo_count', 'is_published', 'created_at']
    list_filter = ['is_published', 'category']
    search_fields = ['title', 'description']
    list_editable = ['is_published']
    inlines = [PhotoInline]
    fieldsets = (
        ('Album Info', {
            'fields': ('title', 'description', 'category', 'event_date', 'cover_photo'),
        }),
        ('Publishing', {
            'fields': ('is_published',),
        }),
    )


@admin.register(Photo)
class PhotoAdmin(admin.ModelAdmin):
    list_display = ['album', 'caption', 'order', 'uploaded_at']
    list_filter = ['album']
    search_fields = ['caption']
    list_editable = ['order']
