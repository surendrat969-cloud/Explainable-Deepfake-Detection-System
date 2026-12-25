"""Audit logging helper that never records secrets or passwords."""

from __future__ import annotations

from typing import Any

from fastapi import Request
from sqlalchemy.orm import Session

from app.models.entities import AuditLog, Notification, User


def log_audit_event(
    db: Session,
    action: str,
    *,
    actor: User | None = None,
    actor_email: str | None = None,
    resource_type: str | None = None,
    resource_id: str | int | None = None,
    status: str = "success",
    request: Request | None = None,
    details: dict[str, Any] | None = None,
) -> None:
    ip_address = request.client.host if (request and request.client) else None
    entry = AuditLog(
        actor_user_id=actor.id if actor else None,
        actor_email=actor.email if actor else actor_email,
        action=action,
        resource_type=resource_type,
        resource_id=str(resource_id) if resource_id is not None else None,
        status=status,
        ip_address=ip_address,
        details_json=details,
    )
    db.add(entry)
    db.commit()


def create_notification(
    db: Session,
    user_id: int,
    title: str,
    message: str,
    category: str = "info",
) -> None:
    db.add(
        Notification(
            user_id=user_id,
            title=title,
            message=message,
            category=category,
        )
    )
    db.commit()
