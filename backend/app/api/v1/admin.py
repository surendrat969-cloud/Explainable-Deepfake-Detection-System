"""Administrator-only API endpoints for analytics, users, models, and audit logs."""

from __future__ import annotations

from collections import defaultdict

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session, joinedload

from app.api.deps import require_admin
from app.db.session import get_db
from app.models.entities import AuditLog, DetectionResult, ModelInfo, Report, Role, User
from app.schemas.admin import (
    AdminAnalyticsResponse,
    AdminUserUpdateRequest,
    AuditLogResponse,
    ModelInfoResponse,
    ModelUpdateRequest,
)
from app.schemas.auth import UserResponse
from app.services.audit import log_audit_event
from app.services.serializers import serialize_model, serialize_user

router = APIRouter(prefix="/admin", tags=["Admin"], dependencies=[Depends(require_admin)])


@router.get("/analytics", response_model=AdminAnalyticsResponse)
def get_admin_analytics(db: Session = Depends(get_db)) -> AdminAnalyticsResponse:
    total_users = int(db.scalar(select(func.count(User.id))) or 0)
    active_users = int(db.scalar(select(func.count(User.id)).where(User.is_active.is_(True))) or 0)
    detections = (
        db.scalars(
            select(DetectionResult)
            .options(joinedload(DetectionResult.owner))
            .order_by(desc(DetectionResult.created_at))
        )
        .unique()
        .all()
    )
    total_reports = int(db.scalar(select(func.count(Report.id))) or 0)

    image_n = sum(1 for d in detections if d.media_type == "image")
    video_n = sum(1 for d in detections if d.media_type == "video")
    authentic = sum(1 for d in detections if d.prediction_label == "real")
    manipulated = sum(1 for d in detections if d.prediction_label == "fake")
    failures = sum(1 for d in detections if d.status == "failed")
    untrained_or_pending = len(detections) - authentic - manipulated - failures

    model_counts: dict[str, int] = defaultdict(int)
    monthly: dict[str, dict[str, int]] = defaultdict(
        lambda: {"total": 0, "authentic": 0, "manipulated": 0, "failed": 0}
    )
    daily: dict[str, dict[str, int]] = defaultdict(
        lambda: {"total": 0, "authentic": 0, "manipulated": 0, "failed": 0}
    )
    for d in detections:
        model_counts[d.model_name] += 1
        mk = d.created_at.strftime("%Y-%m") if d.created_at else "unknown"
        dk = d.created_at.strftime("%Y-%m-%d") if d.created_at else "unknown"
        monthly[mk]["total"] += 1
        daily[dk]["total"] += 1
        if d.prediction_label == "real":
            monthly[mk]["authentic"] += 1
            daily[dk]["authentic"] += 1
        elif d.prediction_label == "fake":
            monthly[mk]["manipulated"] += 1
            daily[dk]["manipulated"] += 1
        elif d.status == "failed":
            monthly[mk]["failed"] += 1
            daily[dk]["failed"] += 1

    recent_analyses = [
        {
            "id": d.id,
            "owner_email": d.owner.email if d.owner else "unknown",
            "media_type": d.media_type,
            "model_name": d.model_name,
            "status": d.status,
            "prediction_label": d.prediction_label,
            "confidence_score": d.confidence_score,
            "created_at": d.created_at.isoformat() if d.created_at else None,
        }
        for d in detections[:20]
    ]

    recent_failures = [
        {
            "id": d.id,
            "media_type": d.media_type,
            "model_name": d.model_name,
            "error_message": d.error_message,
            "created_at": d.created_at.isoformat() if d.created_at else None,
        }
        for d in detections
        if d.status == "failed"
    ][:10]

    return AdminAnalyticsResponse(
        total_users=total_users,
        active_users=active_users,
        total_image_analyses=image_n,
        total_video_analyses=video_n,
        authentic_count=authentic,
        manipulated_count=manipulated,
        untrained_or_pending_count=max(untrained_or_pending, 0),
        processing_failures=failures,
        total_reports=total_reports,
        model_breakdown=[{"model": k, "count": v} for k, v in model_counts.items()],
        monthly_trends=[{"month": m, **vals} for m, vals in sorted(monthly.items())],
        daily_trends=[{"day": day, **vals} for day, vals in sorted(daily.items())[-30:]],
        recent_analyses=recent_analyses,
        recent_failures=recent_failures,
    )


@router.get("/users", response_model=list[UserResponse])
def list_users(
    search: str | None = Query(default=None, max_length=120),
    db: Session = Depends(get_db),
) -> list[UserResponse]:
    query = select(User).options(joinedload(User.role)).order_by(desc(User.created_at))
    if search:
        pat = f"%{search.strip()}%"
        query = query.where(User.email.ilike(pat) | User.full_name.ilike(pat))
    users = db.scalars(query).unique().all()
    return [serialize_user(u) for u in users]


@router.patch("/users/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    payload: AdminUserUpdateRequest,
    request: Request,
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> UserResponse:
    user = db.scalar(select(User).options(joinedload(User.role)).where(User.id == user_id))
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")

    if payload.is_active is not None:
        if user.id == admin_user.id and not payload.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Administrators cannot deactivate their own account.",
            )
        user.is_active = payload.is_active

    if payload.role is not None:
        role = db.scalar(select(Role).where(Role.name == payload.role))
        if not role:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid role.")
        user.role_id = role.id

    db.commit()
    db.refresh(user)
    user = db.scalar(select(User).options(joinedload(User.role)).where(User.id == user.id))
    log_audit_event(
        db,
        "admin.user_update",
        actor=admin_user,
        resource_type="user",
        resource_id=user.id,
        request=request,
        details=payload.model_dump(exclude_none=True),
    )
    return serialize_user(user)


@router.get("/models", response_model=list[ModelInfoResponse])
def admin_list_models(db: Session = Depends(get_db)) -> list[ModelInfoResponse]:
    models = db.scalars(select(ModelInfo).order_by(ModelInfo.is_active.desc(), ModelInfo.name)).all()
    return [serialize_model(m) for m in models]


@router.patch("/models/{model_id}", response_model=ModelInfoResponse)
def admin_update_model(
    model_id: int,
    payload: ModelUpdateRequest,
    request: Request,
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ModelInfoResponse:
    model = db.get(ModelInfo, model_id)
    if not model:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Model not found.")

    if payload.is_active is True:
        # Deactivate other models for clarity
        for other in db.scalars(select(ModelInfo)).all():
            other.is_active = other.id == model.id
    elif payload.is_active is False:
        model.is_active = False

    if payload.description is not None:
        model.description = payload.description
    if payload.dataset_name is not None:
        model.dataset_name = payload.dataset_name

    db.commit()
    db.refresh(model)
    log_audit_event(
        db,
        "admin.model_update",
        actor=admin_user,
        resource_type="model",
        resource_id=model.id,
        request=request,
        details=payload.model_dump(exclude_none=True),
    )
    return serialize_model(model)


@router.get("/audit-logs", response_model=list[AuditLogResponse])
def list_audit_logs(
    limit: int = Query(default=100, ge=1, le=500),
    action: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[AuditLogResponse]:
    query = select(AuditLog).order_by(desc(AuditLog.created_at)).limit(limit)
    if action:
        query = query.where(AuditLog.action.ilike(f"%{action.strip()}%"))
    rows = db.scalars(query).all()
    return [
        AuditLogResponse(
            id=r.id,
            actor_email=r.actor_email,
            action=r.action,
            resource_type=r.resource_type,
            resource_id=r.resource_id,
            status=r.status,
            ip_address=r.ip_address,
            details_json=r.details_json,
            created_at=r.created_at,
        )
        for r in rows
    ]
