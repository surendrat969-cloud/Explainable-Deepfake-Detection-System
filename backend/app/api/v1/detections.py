"""Detection history, detail retrieval, deletion, and PDF report endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from fastapi.responses import FileResponse
from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_current_user, get_current_user_or_query_token
from app.core.config import get_settings
from app.db.session import get_db
from app.models.entities import DetectionResult, Report, UploadedImage, UploadedVideo, User
from app.schemas.auth import MessageResponse
from app.schemas.detection import DetectionListResponse, DetectionResultResponse, ReportResponse
from app.services.audit import log_audit_event
from app.services.pdf_report import generate_pdf_report
from app.services.serializers import serialize_detection

router = APIRouter(prefix="/detections", tags=["Detections & Reports"])


def _load_detection(db: Session, detection_id: int) -> DetectionResult | None:
    return db.scalar(
        select(DetectionResult)
        .options(
            joinedload(DetectionResult.image),
            joinedload(DetectionResult.video),
            joinedload(DetectionResult.gradcam_explanations),
            joinedload(DetectionResult.shap_explanations),
            joinedload(DetectionResult.frames),
            joinedload(DetectionResult.reports),
        )
        .where(DetectionResult.id == detection_id)
    )


@router.get("", response_model=DetectionListResponse)
def list_detections(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=12, ge=1, le=100),
    media_type: str | None = Query(default=None, pattern="^(image|video)$"),
    prediction_label: str | None = Query(default=None, pattern="^(real|fake)$"),
    status_filter: str | None = Query(default=None, alias="status"),
    search: str | None = Query(default=None, max_length=120),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DetectionListResponse:
    query = select(DetectionResult).where(DetectionResult.owner_id == current_user.id)
    if media_type:
        query = query.where(DetectionResult.media_type == media_type)
    if prediction_label:
        query = query.where(DetectionResult.prediction_label == prediction_label)
    if status_filter:
        query = query.where(DetectionResult.status == status_filter)

    if search:
        pattern = f"%{search.strip()}%"
        img_ids = select(UploadedImage.id).where(UploadedImage.original_filename.ilike(pattern))
        vid_ids = select(UploadedVideo.id).where(UploadedVideo.original_filename.ilike(pattern))
        query = query.where(
            DetectionResult.image_id.in_(img_ids)
            | DetectionResult.video_id.in_(vid_ids)
            | DetectionResult.model_name.ilike(pattern)
        )

    total = db.scalar(select(func.count()).select_from(query.subquery())) or 0
    rows = (
        db.scalars(
            query.options(
                joinedload(DetectionResult.image),
                joinedload(DetectionResult.video),
                joinedload(DetectionResult.gradcam_explanations),
                joinedload(DetectionResult.shap_explanations),
                joinedload(DetectionResult.frames),
                joinedload(DetectionResult.reports),
            )
            .order_by(desc(DetectionResult.created_at))
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        .unique()
        .all()
    )

    return DetectionListResponse(
        items=[serialize_detection(r) for r in rows],
        total=int(total),
        page=page,
        page_size=page_size,
    )


@router.get("/reports/all", response_model=list[ReportResponse])
def list_user_reports(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ReportResponse]:
    reports = db.scalars(
        select(Report)
        .where(Report.owner_id == current_user.id)
        .order_by(desc(Report.generated_at))
    ).all()
    return [
        ReportResponse(
            id=r.id,
            detection_id=r.detection_id,
            report_filename=r.report_filename,
            file_size_bytes=r.file_size_bytes,
            download_url=f"/api/v1/detections/reports/{r.id}/download",
            generated_at=r.generated_at,
        )
        for r in reports
    ]


@router.get("/reports/{report_id}/download")
def download_report(
    report_id: int,
    current_user: User = Depends(get_current_user_or_query_token),
    db: Session = Depends(get_db),
) -> FileResponse:
    report = db.get(Report, report_id)
    if not report or (report.owner_id != current_user.id and current_user.role.name != "admin"):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found.")

    settings = get_settings()
    pdf_path = settings.storage_path / "reports" / report.report_filename
    if not pdf_path.is_file():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report file missing.")
    return FileResponse(
        pdf_path,
        media_type="application/pdf",
        filename=report.report_filename,
    )


@router.get("/{detection_id}", response_model=DetectionResultResponse)
def get_detection(
    detection_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DetectionResultResponse:
    det = _load_detection(db, detection_id)
    if not det or (det.owner_id != current_user.id and current_user.role.name != "admin"):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Detection not found.")
    return serialize_detection(det)


@router.post("/{detection_id}/report", response_model=ReportResponse, status_code=status.HTTP_201_CREATED)
def create_report(
    detection_id: int,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ReportResponse:
    det = _load_detection(db, detection_id)
    if not det or (det.owner_id != current_user.id and current_user.role.name != "admin"):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Detection not found.")

    report = generate_pdf_report(db, det)
    log_audit_event(
        db,
        "report.generate",
        actor=current_user,
        resource_type="report",
        resource_id=report.id,
        request=request,
    )
    return ReportResponse(
        id=report.id,
        detection_id=report.detection_id,
        report_filename=report.report_filename,
        file_size_bytes=report.file_size_bytes,
        download_url=f"/api/v1/detections/reports/{report.id}/download",
        generated_at=report.generated_at,
    )


@router.delete("/{detection_id}", response_model=MessageResponse)
def delete_detection(
    detection_id: int,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MessageResponse:
    det = _load_detection(db, detection_id)
    if not det or (det.owner_id != current_user.id and current_user.role.name != "admin"):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Detection not found.")

    settings = get_settings()
    # Best-effort file cleanup for generated artifacts
    for r in det.reports:
        (settings.storage_path / "reports" / r.report_filename).unlink(missing_ok=True)
    for g in det.gradcam_explanations:
        (settings.storage_path / "heatmaps" / g.heatmap_filename).unlink(missing_ok=True)
        (settings.storage_path / "heatmaps" / g.overlay_filename).unlink(missing_ok=True)
    for s in det.shap_explanations:
        if s.plot_filename:
            (settings.storage_path / "heatmaps" / s.plot_filename).unlink(missing_ok=True)
    for f in det.frames:
        (settings.storage_path / "frames" / f.frame_filename).unlink(missing_ok=True)

    db.delete(det)
    db.commit()
    log_audit_event(
        db,
        "detection.delete",
        actor=current_user,
        resource_type="detection",
        resource_id=detection_id,
        request=request,
    )
    return MessageResponse(message="Detection record deleted.")
