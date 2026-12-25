"""Celery task wrapper for asynchronous video processing."""

from __future__ import annotations

from app.db.session import get_session_factory
from app.services.video_processor import process_video_detection
from app.tasks.celery_app import celery_app


def run_video_task_sync(detection_id: int) -> None:
    """Fallback runner used by FastAPI BackgroundTasks when Redis/Celery is offline."""
    session_local = get_session_factory()
    db = session_local()
    try:
        process_video_detection(db, detection_id)
    finally:
        db.close()


if celery_app is not None:

    @celery_app.task(name="edds.process_video_detection")
    def celery_process_video_detection(detection_id: int) -> None:
        run_video_task_sync(detection_id)
else:  # pragma: no cover
    celery_process_video_detection = None
