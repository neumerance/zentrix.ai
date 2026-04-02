from celery import shared_task


@shared_task
def process_event(event_id: int):
    pass


@shared_task
def cleanup_old_events(days: int = 90):
    pass
