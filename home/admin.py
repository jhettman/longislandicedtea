from django.contrib import admin

from .models import Photo, Tag


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    search_fields = ["name"]


@admin.register(Photo)
class PhotoAdmin(admin.ModelAdmin):
    list_display = ["title", "uploaded_by", "created_at"]
    list_filter = ["tags", "uploaded_by", "created_at"]
    search_fields = ["title"]
