from django.db import models


class AlertConfig(models.Model):
    class MinPriority(models.TextChoices):
        HIGH = 'high'
        MEDIUM = 'medium'
        LOW = 'low'

    user = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='alert_configs')
    event_types = models.JSONField(default=list)
    channels = models.JSONField(default=list)
    min_priority = models.CharField(max_length=20, choices=MinPriority.choices, default=MinPriority.MEDIUM)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"AlertConfig for {self.user}"


class Alert(models.Model):
    class Channel(models.TextChoices):
        SMS = 'sms'
        PUSH = 'push'
        WEBHOOK = 'webhook'
        DASHBOARD = 'dashboard'

    class Status(models.TextChoices):
        PENDING = 'pending'
        SENT = 'sent'
        FAILED = 'failed'
        ACKNOWLEDGED = 'acknowledged'

    event = models.ForeignKey('events.Event', on_delete=models.CASCADE, related_name='alerts')
    channel = models.CharField(max_length=20, choices=Channel.choices)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    recipient = models.CharField(max_length=255)
    error_message = models.TextField(blank=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.channel} alert for event {self.event_id}"


class WebhookEndpoint(models.Model):
    class AuthType(models.TextChoices):
        NONE = 'none'
        API_KEY = 'api_key'
        BEARER = 'bearer'
        HMAC = 'hmac'

    name = models.CharField(max_length=255)
    url = models.URLField()
    auth_type = models.CharField(max_length=20, choices=AuthType.choices, default=AuthType.NONE)
    auth_value = models.CharField(max_length=500, blank=True)
    event_types = models.JSONField(default=list)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name
