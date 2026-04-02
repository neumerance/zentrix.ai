from celery import shared_task


@shared_task
def dispatch_alert(event_id: int):
    pass


@shared_task
def send_sms_alert(alert_id: int):
    pass


@shared_task
def send_push_notification(alert_id: int):
    pass


@shared_task
def send_webhook_alert(alert_id: int):
    pass
