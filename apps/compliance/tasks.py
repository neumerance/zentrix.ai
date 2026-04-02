from celery import shared_task


@shared_task
def enforce_retention_policies():
    pass


@shared_task
def generate_compliance_report():
    pass
