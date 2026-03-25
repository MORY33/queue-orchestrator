from celery import Celery

from app.core.config import settings

celery = Celery(
    "queue_manager",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

celery.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
)

celery.autodiscover_tasks(["app.worker"])


def dispatch_task(task_id: str, task_type: str, payload: dict | None):
    celery.send_task("app.worker.tasks.run_task", args=[task_id, task_type, payload])


def revoke_task(celery_task_id: str):
    celery.control.revoke(celery_task_id, terminate=True, signal="SIGTERM")
