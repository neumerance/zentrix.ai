from django.db import models


class RetentionPolicy(models.Model):
    name = models.CharField(max_length=255)
    model_name = models.CharField(max_length=100)
    retention_days = models.PositiveIntegerField(default=90)
    delete_media = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)
    last_run = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = 'Retention policies'

    def __str__(self):
        return self.name


class DataAccessLog(models.Model):
    user = models.ForeignKey('users.User', on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=50)
    resource_type = models.CharField(max_length=100)
    resource_id = models.CharField(max_length=100)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    details = models.JSONField(default=dict)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.action} on {self.resource_type}:{self.resource_id}"
