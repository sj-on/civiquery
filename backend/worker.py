import os
from celery import Celery

# Create the celery instance
celery_app = Celery(
    "civiquery_worker", # Give it a unique name
    broker=os.getenv("REDIS_URL", "redis://redis:6379/0"),
    backend=os.getenv("REDIS_URL", "redis://redis:6379/0")
)

celery_app.conf.update(
    task_track_started=True,
    timezone='UTC',
    enable_utc=True,
)

# IMPORTANT: Import tasks here so Celery "sees" them
import tasks