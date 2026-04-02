from celery import shared_task


@shared_task
def deactivate_inactive_users(days: int = 90):
    pass
