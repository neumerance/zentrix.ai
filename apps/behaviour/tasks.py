from celery import shared_task


@shared_task
def evaluate_behaviour_rules(camera_id: int, detections: list):
    pass
