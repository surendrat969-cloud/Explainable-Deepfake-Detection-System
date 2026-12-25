"""Video frame extraction and frame-level deepfake analysis service."""

from __future__ import annotations

import logging
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.entities import DetectionResult, FrameAnalysis, GradCamExplanation, UploadedVideo
from app.services.audit import create_notification
from app.services.inference import ModelNotTrainedError, is_model_trained, run_image_inference
from app.services.media import extract_sampled_frames

logger = logging.getLogger(__name__)

VIDEO_LIMITATIONS_NOTE = (
    "Frame-based analysis evaluates only sampled visual frames using an image classifier. "
    "It does NOT prove the authenticity of an entire video, and does not inspect audio tracks, "
    "temporal lip-sync consistency, or skipped intermediate frames."
)


def process_video_detection(db: Session, detection_id: int) -> None:
    """Extract frames with OpenCV and classify each sampled frame if weights exist."""
    settings = get_settings()
    detection = db.get(DetectionResult, detection_id)
    if not detection or detection.media_type != "video" or not detection.video_id:
        return

    video = db.get(UploadedVideo, detection.video_id)
    if not video:
        detection.status = "failed"
        detection.error_message = "Associated video record not found."
        db.commit()
        return

    video_path = settings.storage_path / "uploads" / "videos" / video.storage_filename
    frames_dir = settings.storage_path / "frames"

    try:
        detection.status = "processing"
        detection.progress_percent = 10
        detection.limitations_note = VIDEO_LIMITATIONS_NOTE
        db.commit()

        extracted = extract_sampled_frames(
            video_path=video_path,
            output_dir=frames_dir,
            prefix=f"det{detection.id}",
            sample_interval_seconds=detection.sample_interval_seconds or 1.0,
            max_frames=30,
        )
        detection.frames_extracted = len(extracted)
        detection.progress_percent = 40
        db.commit()

        # Persist extracted frames even if model is not trained yet (real OpenCV extraction!)
        frame_rows: list[FrameAnalysis] = []
        for item in extracted:
            row = FrameAnalysis(
                detection_id=detection.id,
                frame_index=item["frame_index"],
                timestamp_ms=item["timestamp_ms"],
                frame_filename=item["frame_filename"],
                faces_detected=item["faces_detected"],
            )
            db.add(row)
            frame_rows.append(row)
        db.commit()

        if not is_model_trained(detection.model_name):
            detection.status = "model_not_trained"
            detection.progress_percent = 100
            detection.summary = (
                f"Successfully extracted {len(frame_rows)} sampled frames using OpenCV. "
                f"Frame classification was skipped because model '{detection.model_name}' "
                "has no trained checkpoint in ml/weights/. No predictions were fabricated."
            )
            detection.analyzed_at = datetime.now(timezone.utc)
            db.commit()
            create_notification(
                db,
                detection.owner_id,
                "Video Frames Extracted",
                f"{len(frame_rows)} frames extracted from {video.original_filename}. "
                "Train a model checkpoint to run classification.",
                category="warning",
            )
            return

        suspicious = 0
        fake_probs: list[float] = []
        total = max(len(frame_rows), 1)
        for idx, row in enumerate(frame_rows):
            frame_path = frames_dir / row.frame_filename
            pred = run_image_inference(
                frame_path,
                model_name=detection.model_name,
                model_version=detection.model_version,
                generate_gradcam=(idx < 3),  # Save Grad-CAM for up to first 3 or suspicious
                generate_shap=False,
            )
            row.prediction_label = pred.prediction_label
            row.confidence_score = pred.confidence_score
            row.fake_probability = pred.fake_probability
            row.is_suspicious = pred.prediction_label == "fake"
            if row.is_suspicious:
                suspicious += 1
            fake_probs.append(pred.fake_probability)

            if pred.gradcam_data:
                row.gradcam_filename = pred.gradcam_data["overlay_filename"]
                db.add(
                    GradCamExplanation(
                        detection_id=detection.id,
                        frame_analysis_id=row.id,
                        method=pred.gradcam_data["method"],
                        target_layer=pred.gradcam_data["target_layer"],
                        heatmap_filename=pred.gradcam_data["heatmap_filename"],
                        overlay_filename=pred.gradcam_data["overlay_filename"],
                        caveat_note=pred.gradcam_data["caveat_note"],
                    )
                )

            detection.frames_analyzed = idx + 1
            detection.progress_percent = 40 + int(((idx + 1) / total) * 58)
            db.commit()

        avg_fake = sum(fake_probs) / len(fake_probs) if fake_probs else 0.0
        detection.suspicious_frames_count = suspicious
        detection.fake_probability = round(avg_fake, 4)
        detection.real_probability = round(1.0 - avg_fake, 4)
        if suspicious > 0:
            detection.prediction_label = "fake"
            detection.verdict_text = "POTENTIALLY MANIPULATED VIDEO"
            detection.confidence_score = round(max(avg_fake, 0.5), 4)
        else:
            detection.prediction_label = "real"
            detection.verdict_text = "NO MANIPULATION DETECTED IN SAMPLED FRAMES"
            detection.confidence_score = round(1.0 - avg_fake, 4)

        detection.status = "completed"
        detection.progress_percent = 100
        detection.summary = (
            f"Analyzed {len(frame_rows)} sampled frames using {detection.model_name}. "
            f"{suspicious} frame(s) were flagged as potentially manipulated."
        )
        detection.analyzed_at = datetime.now(timezone.utc)
        db.commit()
        create_notification(
            db,
            detection.owner_id,
            "Video Analysis Complete",
            detection.summary,
            category="warning" if suspicious > 0 else "success",
        )
    except ModelNotTrainedError as exc:
        detection.status = "model_not_trained"
        detection.error_message = str(exc)
        detection.progress_percent = 100
        db.commit()
    except Exception as exc:
        logger.exception("Video processing failed for detection %s: %s", detection_id, exc)
        detection.status = "failed"
        detection.error_message = f"Video processing error: {type(exc).__name__}"
        detection.progress_percent = 100
        db.commit()
