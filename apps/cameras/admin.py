from django.contrib import admin

from apps.cameras.models import Camera


@admin.register(Camera)
class CameraAdmin(admin.ModelAdmin):
    list_display = ('name', 'location', 'status', 'is_active', 'last_seen', 'created_at')
    list_filter = ('status', 'is_active')
    search_fields = ('name', 'location', 'rtsp_url')
