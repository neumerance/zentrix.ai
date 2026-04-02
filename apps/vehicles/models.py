from django.db import models


class WatchlistPlate(models.Model):
    class AlertPriority(models.TextChoices):
        HIGH = 'high'
        MEDIUM = 'medium'
        LOW = 'low'

    plate_number = models.CharField(max_length=20, unique=True)
    description = models.TextField(blank=True)
    alert_priority = models.CharField(max_length=20, choices=AlertPriority.choices, default=AlertPriority.HIGH)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.plate_number


class VehicleEvent(models.Model):
    camera = models.ForeignKey('cameras.Camera', on_delete=models.CASCADE, related_name='vehicle_events')
    plate_number = models.CharField(max_length=20, blank=True)
    plate_confidence = models.FloatField(default=0.0)
    vehicle_type = models.CharField(max_length=50, blank=True)
    vehicle_make = models.CharField(max_length=100, blank=True)
    vehicle_model = models.CharField(max_length=100, blank=True)
    vehicle_color = models.CharField(max_length=50, blank=True)
    snapshot_path = models.CharField(max_length=500, blank=True)
    is_watchlist_match = models.BooleanField(default=False)
    track_id = models.IntegerField(null=True, blank=True)
    detected_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-detected_at']

    def __str__(self):
        return f"{self.plate_number} @ {self.detected_at}"
