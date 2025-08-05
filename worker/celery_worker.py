# worker.py
from app.celery_app import celery_app

# Optional: autodiscover tasks if using `@shared_task`
# celery_app.autodiscover_tasks()
