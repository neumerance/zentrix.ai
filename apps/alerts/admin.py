from django.contrib import admin

from apps.alerts.models import Alert, AlertConfig, WebhookEndpoint


@admin.register(AlertConfig)
class AlertConfigAdmin(admin.ModelAdmin):
    list_display = ('user', 'min_priority', 'is_active', 'created_at')
    list_filter = ('min_priority', 'is_active')
    raw_id_fields = ('user',)


@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    list_display = ('event', 'channel', 'status', 'recipient', 'sent_at', 'created_at')
    list_filter = ('channel', 'status')
    search_fields = ('recipient',)
    raw_id_fields = ('event',)


@admin.register(WebhookEndpoint)
class WebhookEndpointAdmin(admin.ModelAdmin):
    list_display = ('name', 'url', 'auth_type', 'is_active', 'created_at')
    list_filter = ('auth_type', 'is_active')
    search_fields = ('name', 'url')
