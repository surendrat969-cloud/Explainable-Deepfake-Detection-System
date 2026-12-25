"""Pydantic schemas for admin dashboard, user management, model registry, and audit logs."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class AdminUserUpdateRequest(BaseModel):
    is_active: bool | None = None
    role: str | None = Field(default=None, pattern="^(user|admin)$")


class ModelInfoResponse(BaseModel):
    id: int
    name: str
    architecture: str
    version: str
    description: str | None = None
    weights_path: str | None = None
    dataset_name: str | None = None
    training_status: str
    is_active: bool
    supports_gradcam: bool
    supports_shap: bool
    supports_attention: bool
    metrics_json: dict[str, Any] | None = None
    trained_at: datetime | None = None
    created_at: datetime


class ModelUpdateRequest(BaseModel):
    is_active: bool | None = None
    description: str | None = None
    dataset_name: str | None = None


class AuditLogResponse(BaseModel):
    id: int
    actor_email: str | None = None
    action: str
    resource_type: str | None = None
    resource_id: str | None = None
    status: str
    ip_address: str | None = None
    details_json: dict[str, Any] | None = None
    created_at: datetime


class AdminAnalyticsResponse(BaseModel):
    total_users: int
    active_users: int
    total_image_analyses: int
    total_video_analyses: int
    authentic_count: int
    manipulated_count: int
    untrained_or_pending_count: int
    processing_failures: int
    total_reports: int
    model_breakdown: list[dict[str, Any]]
    monthly_trends: list[dict[str, Any]]
    daily_trends: list[dict[str, Any]] = []
    recent_analyses: list[dict[str, Any]] = []
    recent_failures: list[dict[str, Any]]
