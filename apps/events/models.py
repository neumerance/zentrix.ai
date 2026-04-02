from django.db import models


class Event(models.Model):
    class EventType(models.TextChoices):
        PERSON_DETECTED = 'person_detected'
        FACE_RECOGNIZED = 'face_recognized'
        FACE_UNKNOWN = 'face_unknown'
        VEHICLE_DETECTED = 'vehicle_detected'
        PLATE_RECOGNIZED = 'plate_recognized'
        WATCHLIST_MATCH = 'watchlist_match'
        INTRUSION = 'intrusion'
        LOITERING = 'loitering'
        AGGRESSION = 'aggression'

    class Priority(models.TextChoices):
        HIGH = 'high'
        MEDIUM = 'medium'
        LOW = 'low'

    camera = models.ForeignKey('cameras.Camera', on_delete=models.CASCADE, related_name='events')
    event_type = models.CharField(max_length=30, choices=EventType.choices)
    priority = models.CharField(max_length=20, choices=Priority.choices, default=Priority.LOW)
    confidence = models.FloatField(default=0.0)
    snapshot_path = models.CharField(max_length=500, blank=True)
    clip_path = models.CharField(max_length=500, blank=True)
    thumbnail_path = models.CharField(max_length=500, blank=True)
    metadata = models.JSONField(default=dict)
    track_id = models.IntegerField(null=True, blank=True)
    face_profile = models.ForeignKey(
        'faces.FaceProfile', on_delete=models.SET_NULL, null=True, blank=True
    )
    is_acknowledged = models.BooleanField(default=False)
    acknowledged_by = models.ForeignKey(
        'users.User', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='acknowledged_events',
    )
    acknowledged_at = models.DateTimeField(null=True, blank=True)
    detected_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-detected_at']
        indexes = [
            models.Index(fields=['-detected_at']),
            models.Index(fields=['event_type', '-detected_at']),
            models.Index(fields=['camera', '-detected_at']),
            models.Index(fields=['priority', '-detected_at']),
        ]

    def __str__(self):
        return f"{self.event_type} @ {self.detected_at}"
