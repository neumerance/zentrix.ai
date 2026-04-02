from django.contrib import admin

from apps.events.models import Event


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('event_type', 'camera', 'priority', 'confidence', 'is_acknowledged', 'detected_at')
    list_filter = ('event_type', 'priority', 'is_acknowledged')
    search_fields = ('event_type',)
    raw_id_fields = ('camera', 'face_profile', 'acknowledged_by')
    readonly_fields = ('created_at',)
