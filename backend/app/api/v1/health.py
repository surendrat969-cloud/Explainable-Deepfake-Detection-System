"""Health, readiness, and public system capability endpoints."""

from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter

from app import __version__
from app.core.config import get_settings
from app.db.session import check_database_connection
from app.ml.device import detect_compute_device, discover_trained_weights
from app.schemas.health import (
    HealthResponse,
    ReadinessCheckItem,
    ReadinessResponse,
    SystemInfoResponse,
)
from app.tasks.celery_app import check_redis_connection

router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["System"])
def health_check() -> HealthResponse:
    """Basic liveness probe."""
    settings = get_settings()
    return HealthResponse(
        status="ok",
        service=settings.app_name,
        version=__version__,
        environment=settings.app_env,
        timestamp=datetime.now(timezone.utc),
    )


@router.get("/health/ready", response_model=ReadinessResponse, tags=["System"])
def readiness_check() -> ReadinessResponse:
    """Dependency readiness probe for database, Redis, and storage."""
    settings = get_settings()

    db_ok, db_detail = check_database_connection()
    redis_ok, redis_detail = check_redis_connection(settings.redis_url)
    storage_ok = settings.storage_path.exists() and settings.storage_path.is_dir()

    checks = {
        "database": ReadinessCheckItem(
            status="ok" if db_ok else "unavailable",
            detail=f"{settings.database_backend}: {db_detail}",
        ),
        "redis": ReadinessCheckItem(
            status="ok" if redis_ok else "unavailable",
            detail=redis_detail,
        ),
        "storage": ReadinessCheckItem(
            status="ok" if storage_ok else "unavailable",
            detail="writable directory present" if storage_ok else "storage directory missing",
        ),
    }

    overall_status = "ready" if (db_ok and storage_ok) else "degraded"
    return ReadinessResponse(
        status=overall_status,
        checks=checks,
        timestamp=datetime.now(timezone.utc),
    )


@router.get("/system/info", response_model=SystemInfoResponse, tags=["System"])
def system_info() -> SystemInfoResponse:
    """Return honest, non-sensitive runtime & ML capability metadata."""
    settings = get_settings()
    return SystemInfoResponse(
        app_name=settings.app_name,
        version=__version__,
        environment=settings.app_env,
        database_backend=settings.database_backend,
        active_image_model=settings.active_image_model,
        active_video_frame_model=settings.active_video_frame_model,
        compute=detect_compute_device(allow_gpu=settings.allow_gpu),
        trained_weights_found=discover_trained_weights(settings.ml_weights_path),
        implemented_phase="Full Stack (Phases 1-14)",
    )
