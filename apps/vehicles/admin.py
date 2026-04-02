from django.contrib import admin

from apps.vehicles.models import VehicleEvent, WatchlistPlate


@admin.register(WatchlistPlate)
class WatchlistPlateAdmin(admin.ModelAdmin):
    list_display = ('plate_number', 'alert_priority', 'is_active', 'created_at')
    list_filter = ('alert_priority', 'is_active')
    search_fields = ('plate_number', 'description')


@admin.register(VehicleEvent)
class VehicleEventAdmin(admin.ModelAdmin):
    list_display = ('plate_number', 'camera', 'vehicle_type', 'is_watchlist_match', 'detected_at')
    list_filter = ('is_watchlist_match', 'vehicle_type')
    search_fields = ('plate_number', 'vehicle_make', 'vehicle_model')
    raw_id_fields = ('camera',)
