from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = 'admin'
        OPERATOR = 'operator'
        VIEWER = 'viewer'
        DPO = 'dpo'

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.VIEWER)
    phone_number = models.CharField(max_length=20, blank=True)
    fcm_token = models.CharField(max_length=500, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['username']

    def __str__(self):
        return self.username
