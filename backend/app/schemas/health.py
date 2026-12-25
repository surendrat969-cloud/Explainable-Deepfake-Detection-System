"""Health and system status response schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class HealthResponse(BaseModel):
    """Liveness health check payload."""

    status: Literal["ok"]
    service: str
    version: str
    environment: str
    timestamp: datetime


class ReadinessCheckItem(BaseModel):
    """Individual dependency readiness state."""

    status: Literal["ok", "unavailable", "not_configured"]
    detail: str


class ReadinessResponse(BaseModel):
    """Readiness probe aggregating database, Redis, and storage checks."""

    status: Literal["ready", "degraded"]
    checks: dict[str, ReadinessCheckItem]
    timestamp: datetime


class ComputeDeviceInfo(BaseModel):
    """Honest report of available inference compute backend."""

    pytorch_installed: bool
    cuda_available: bool
    active_device: str
    device_name: str | None = None
    note: str


class SystemInfoResponse(BaseModel):
    """Public non-sensitive system capabilities summary."""

    app_name: str
    version: str
    environment: str
    database_backend: str
    active_image_model: str
    active_video_frame_model: str
    compute: ComputeDeviceInfo
    trained_weights_found: list[str]
    implemented_phase: str
