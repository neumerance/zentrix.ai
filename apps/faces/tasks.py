from celery import shared_task


@shared_task
def generate_face_embedding(profile_id: int):
    pass
