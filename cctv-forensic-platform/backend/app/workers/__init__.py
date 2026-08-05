"""
Celery configuration and background tasks
"""
from celery import Celery
from ..core.config import get_settings

settings = get_settings()

# Create Celery app
celery_app = Celery(
    "cctv_forensic",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=[
        "app.workers.tasks.video_tasks",
        "app.workers.tasks.analysis_tasks",
        "app.workers.tasks.enhancement_tasks",
        "app.workers.tasks.ocr_tasks",
        "app.workers.tasks.report_tasks",
    ]
)

# Configure Celery
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=settings.MAX_VIDEO_LENGTH_SECONDS + 300,
    worker_prefetch_multiplier=1,
)
