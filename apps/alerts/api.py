from django.shortcuts import get_object_or_404
from ninja import Router

from apps.alerts.models import Alert, AlertConfig, WebhookEndpoint
from apps.alerts.schemas import (
    AlertConfigIn,
    AlertConfigOut,
    AlertConfigUpdate,
    AlertOut,
    WebhookEndpointIn,
    WebhookEndpointOut,
    WebhookEndpointUpdate,
)

router = Router(tags=['Alerts'])


# Alert Configs

@router.get('/configs/', response=list[AlertConfigOut])
def list_alert_configs(request):
    return AlertConfig.objects.all()


@router.get('/configs/{config_id}', response=AlertConfigOut)
def get_alert_config(request, config_id: int):
    return get_object_or_404(AlertConfig, id=config_id)


@router.post('/configs/', response={201: AlertConfigOut})
def create_alert_config(request, payload: AlertConfigIn):
    config = AlertConfig.objects.create(user=request.user, **payload.dict())
    return 201, config


@router.patch('/configs/{config_id}', response=AlertConfigOut)
def update_alert_config(request, config_id: int, payload: AlertConfigUpdate):
    config = get_object_or_404(AlertConfig, id=config_id)
    for attr, value in payload.dict(exclude_unset=True).items():
        setattr(config, attr, value)
    config.save()
    return config


@router.delete('/configs/{config_id}', response={204: None})
def delete_alert_config(request, config_id: int):
    config = get_object_or_404(AlertConfig, id=config_id)
    config.delete()
    return 204, None


# Alerts

@router.get('/', response=list[AlertOut])
def list_alerts(request, status: str = None, channel: str = None):
    qs = Alert.objects.all()
    if status:
        qs = qs.filter(status=status)
    if channel:
        qs = qs.filter(channel=channel)
    return qs[:100]


@router.get('/{alert_id}', response=AlertOut)
def get_alert(request, alert_id: int):
    return get_object_or_404(Alert, id=alert_id)


# Webhook Endpoints

@router.get('/webhooks/', response=list[WebhookEndpointOut])
def list_webhooks(request):
    return WebhookEndpoint.objects.all()


@router.get('/webhooks/{webhook_id}', response=WebhookEndpointOut)
def get_webhook(request, webhook_id: int):
    return get_object_or_404(WebhookEndpoint, id=webhook_id)


@router.post('/webhooks/', response={201: WebhookEndpointOut})
def create_webhook(request, payload: WebhookEndpointIn):
    webhook = WebhookEndpoint.objects.create(**payload.dict())
    return 201, webhook


@router.patch('/webhooks/{webhook_id}', response=WebhookEndpointOut)
def update_webhook(request, webhook_id: int, payload: WebhookEndpointUpdate):
    webhook = get_object_or_404(WebhookEndpoint, id=webhook_id)
    for attr, value in payload.dict(exclude_unset=True).items():
        setattr(webhook, attr, value)
    webhook.save()
    return webhook


@router.delete('/webhooks/{webhook_id}', response={204: None})
def delete_webhook(request, webhook_id: int):
    webhook = get_object_or_404(WebhookEndpoint, id=webhook_id)
    webhook.delete()
    return 204, None
