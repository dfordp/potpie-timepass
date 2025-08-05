# app/celery_app.py
from celery import Celery
from app.config import settings

celery_app = Celery(
    "autocode-reviewer",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
)

celery_app.conf.task_routes = {
    "app.tasks.*": {"queue": "celery"},  # 🔄 changed from 'default' to 'celery'
}


# 👇 Without this, tasks won't register
import app.tasks
