"""Celery application configuration for asynchronous video processing (Phase 8-9)."""

from __future__ import annotations

from app.core.config import get_settings


def create_celery_app():
    """Instantiate Celery only when the package is installed."""
    from celery import Celery  # type: ignore[import-not-found]

    settings = get_settings()
    app = Celery(
        "deepfake_detection_worker",
        broker=settings.celery_broker_url,
        backend=settings.celery_result_backend,
    )
    app.conf.update(
        task_serializer="json",
        accept_content=["json"],
        result_serializer="json",
        timezone="UTC",
        enable_utc=True,
        task_track_started=True,
    )
    return app


def check_redis_connection(redis_url: str) -> tuple[bool, str]:
    """Probe Redis availability without failing startup when Redis is absent."""
    try:
        import redis  # type: ignore[import-not-found]
    except ImportError:
        return False, "redis package not installed"

    try:
        client = redis.from_url(redis_url, socket_connect_timeout=1.0, socket_timeout=1.0)
        client.ping()
        return True, "ok"
    except Exception as exc:
        return False, type(exc).__name__


try:
    celery_app = create_celery_app()
except ImportError:  # pragma: no cover - optional until Celery is installed
    celery_app = None
