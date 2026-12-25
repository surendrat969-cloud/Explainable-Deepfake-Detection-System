"""Video upload, OpenCV frame extraction, and async Celery/background analysis APIs."""

from __future__ import annotations

from pathlib import Path

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    File,
    HTTPException,
    Request,
    UploadFile,
    status,
)
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_current_user, get_current_user_or_query_token
from app.core.config import get_settings
from app.core.validation import (
    generate_storage_filename,
    sanitize_filename,
    sha256_bytes,
    verify_video_signature,
)
from app.db.session import get_db
from app.models.entities import DetectionResult, FrameAnalysis, ModelInfo, UploadedVideo, User
from app.schemas.detection import (
    AnalyzeVideoRequest,
    DetectionResultResponse,
    VideoUploadResponse,
)
from app.services.audit import log_audit_event
from app.services.media import inspect_video_file
from app.services.serializers import serialize_detection
from app.tasks.celery_app import check_redis_connection
from app.tasks.video_tasks import celery_process_video_detection, run_video_task_sync

router = APIRouter(prefix="/videos", tags=["Video Detection"])


@router.post("/upload", response_model=VideoUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_video(
    request: Request,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> VideoUploadResponse:
    settings = get_settings()
    raw_bytes = await file.read()
    max_bytes = settings.max_video_size_mb * 1024 * 1024
    if len(raw_bytes) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Video exceeds maximum size of {settings.max_video_size_mb} MB.",
        )

    safe_name = sanitize_filename(file.filename or "video.mp4")
    valid, mime_or_err = verify_video_signature(raw_bytes, safe_name)
    if not valid:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=mime_or_err)

    storage_name = generate_storage_filename(safe_name, ".mp4")
    dest_dir = settings.storage_path / "uploads" / "videos"
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest_path = dest_dir / storage_name
    dest_path.write_bytes(raw_bytes)

    try:
        meta = inspect_video_file(dest_path)
    except Exception:
        # Keep graceful fallback if container header passed magic bytes but codec missing
        meta = None

    video = UploadedVideo(
        owner_id=current_user.id,
        original_filename=safe_name,
        storage_filename=storage_name,
        mime_type=mime_or_err,
        file_size_bytes=len(raw_bytes),
        sha256_hash=sha256_bytes(raw_bytes),
        duration_seconds=meta.duration_seconds if meta else None,
        fps=meta.fps if meta else None,
        total_frames=meta.total_frames if meta else None,
        width=meta.width if meta else None,
        height=meta.height if meta else None,
    )
    db.add(video)
    db.commit()
    db.refresh(video)

    log_audit_event(
        db,
        "video.upload",
        actor=current_user,
        resource_type="video",
        resource_id=video.id,
        request=request,
        details={"size": len(raw_bytes)},
    )
    return VideoUploadResponse(
        id=video.id,
        original_filename=video.original_filename,
        mime_type=video.mime_type,
        file_size_bytes=video.file_size_bytes,
        sha256_hash=video.sha256_hash,
        duration_seconds=video.duration_seconds,
        fps=video.fps,
        total_frames=video.total_frames,
        width=video.width,
        height=video.height,
        created_at=video.created_at,
    )


@router.post("/{video_id}/analyze", response_model=DetectionResultResponse)
def analyze_video(
    video_id: int,
    payload: AnalyzeVideoRequest,
    background_tasks: BackgroundTasks,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DetectionResultResponse:
    settings = get_settings()
    video = db.get(UploadedVideo, video_id)
    if not video or (video.owner_id != current_user.id and current_user.role.name != "admin"):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Video not found.")

    model_name = payload.model_name or settings.active_video_frame_model
    model_row = db.scalar(select(ModelInfo).where(ModelInfo.name == model_name))
    model_version = model_row.version if model_row else "1.0.0"

    detection = DetectionResult(
        owner_id=video.owner_id,
        media_type="video",
        video_id=video.id,
        model_id=model_row.id if model_row else None,
        model_name=model_name,
        model_version=model_version,
        status="pending",
        progress_percent=0,
        sample_interval_seconds=payload.sample_interval_seconds,
        limitations_note=(
            "Frame-based analysis inspects sampled frames only and does not prove the authenticity "
            "of the entire video or its audio track."
        ),
    )
    db.add(detection)
    db.commit()
    db.refresh(detection)

    # Dispatch via Celery + Redis when available, else FastAPI BackgroundTasks
    redis_ok, _ = check_redis_connection(settings.redis_url)
    if redis_ok and celery_process_video_detection is not None:
        task = celery_process_video_detection.delay(detection.id)
        detection.celery_task_id = task.id
        db.commit()
    else:
        background_tasks.add_task(run_video_task_sync, detection.id)

    log_audit_event(
        db,
        "video.analyze_start",
        actor=current_user,
        resource_type="detection",
        resource_id=detection.id,
        request=request,
        details={"dispatch": "celery" if redis_ok else "background_tasks"},
    )
    loaded = db.scalar(
        select(DetectionResult)
        .options(joinedload(DetectionResult.video), joinedload(DetectionResult.frames))
        .where(DetectionResult.id == detection.id)
    )
    return serialize_detection(loaded)


@router.get("/{video_id}/file")
def get_video_file(
    video_id: int,
    current_user: User = Depends(get_current_user_or_query_token),
    db: Session = Depends(get_db),
) -> FileResponse:
    settings = get_settings()
    video = db.get(UploadedVideo, video_id)
    if not video or (video.owner_id != current_user.id and current_user.role.name != "admin"):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Video not found.")
    path = settings.storage_path / "uploads" / "videos" / video.storage_filename
    if not path.is_file():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Stored video missing.")
    return FileResponse(path, media_type=video.mime_type)


@router.get("/frames/file/{filename}")
def get_frame_file(
    filename: str,
    current_user: User = Depends(get_current_user_or_query_token),
    db: Session = Depends(get_db),
) -> FileResponse:
    safe = Path(filename).name
    frame = db.scalar(
        select(FrameAnalysis)
        .options(joinedload(FrameAnalysis.detection))
        .where(FrameAnalysis.frame_filename == safe)
    )
    if not frame or (
        frame.detection.owner_id != current_user.id and current_user.role.name != "admin"
    ):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Frame not found.")

    settings = get_settings()
    path = settings.storage_path / "frames" / safe
    if not path.is_file():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Frame image missing.")
    return FileResponse(path, media_type="image/jpeg")
