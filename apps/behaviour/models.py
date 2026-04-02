from django.db import models


class ROIZone(models.Model):
    class ZoneType(models.TextChoices):
        RESTRICTED = 'restricted'
        MONITORING = 'monitoring'
        COUNTING = 'counting'

    camera = models.ForeignKey('cameras.Camera', on_delete=models.CASCADE, related_name='roi_zones')
    name = models.CharField(max_length=255)
    zone_type = models.CharField(max_length=20, choices=ZoneType.choices)
    polygon = models.JSONField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'ROI Zone'
        verbose_name_plural = 'ROI Zones'

    def __str__(self):
        return f"{self.camera.name} - {self.name}"


class BehaviourRule(models.Model):
    class RuleType(models.TextChoices):
        INTRUSION = 'intrusion'
        LOITERING = 'loitering'
        AGGRESSION = 'aggression'
        CROWD = 'crowd'
        LINE_CROSSING = 'line_crossing'

    class AlertPriority(models.TextChoices):
        HIGH = 'high'
        MEDIUM = 'medium'
        LOW = 'low'

    zone = models.ForeignKey(ROIZone, on_delete=models.CASCADE, related_name='rules')
    rule_type = models.CharField(max_length=30, choices=RuleType.choices)
    parameters = models.JSONField(default=dict)
    alert_priority = models.CharField(max_length=20, choices=AlertPriority.choices, default=AlertPriority.MEDIUM)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.zone.name} - {self.rule_type}"
