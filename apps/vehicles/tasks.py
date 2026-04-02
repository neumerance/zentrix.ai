from celery import shared_task


@shared_task
def check_watchlist_match(plate_number: str):
    pass
