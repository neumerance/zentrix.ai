from django.db import models


class Camera(models.Model):
    class Status(models.TextChoices):
        ONLINE = 'online'
        OFFLINE = 'offline'
        ERROR = 'error'

    name = models.CharField(max_length=255)
    rtsp_url = models.URLField()
    location = models.CharField(max_length=255, blank=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OFFLINE)
    onvif_host = models.GenericIPAddressField(null=True, blank=True)
    onvif_port = models.PositiveIntegerField(default=80, null=True, blank=True)
    onvif_username = models.CharField(max_length=255, blank=True)
    onvif_password = models.CharField(max_length=255, blank=True)
    snapshot_url = models.URLField(blank=True)
    resolution_width = models.PositiveIntegerField(null=True, blank=True)
    resolution_height = models.PositiveIntegerField(null=True, blank=True)
    fps = models.PositiveIntegerField(default=25)
    last_seen = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name
