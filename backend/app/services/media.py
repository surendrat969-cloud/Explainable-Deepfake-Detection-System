"""OpenCV media inspection, face detection, and video frame extraction utilities."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np
from PIL import Image


@dataclass
class ImageMetadata:
    width: int
    height: int
    faces_detected: int


@dataclass
class VideoMetadata:
    duration_seconds: float
    fps: float
    total_frames: int
    width: int
    height: int


def _get_face_cascade() -> cv2.CascadeClassifier | None:
    cascade_path = Path(cv2.data.haarcascades) / "haarcascade_frontalface_default.xml"
    if not cascade_path.is_file():
        return None
    cascade = cv2.CascadeClassifier(str(cascade_path))
    return cascade if not cascade.empty() else None


def detect_faces_rgb(rgb_image: np.ndarray) -> list[tuple[int, int, int, int]]:
    """Return (x, y, w, h) bounding boxes for frontal faces detected by OpenCV."""
    cascade = _get_face_cascade()
    if cascade is None:
        return []
    gray = cv2.cvtColor(rgb_image, cv2.COLOR_RGB2GRAY)
    faces = cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(36, 36))
    return [(int(x), int(y), int(w), int(h)) for (x, y, w, h) in faces]


def inspect_image_file(image_path: Path) -> ImageMetadata:
    """Read image dimensions and count detected faces."""
    with Image.open(image_path) as img:
        rgb = np.array(img.convert("RGB"))
    height, width = rgb.shape[:2]
    faces = detect_faces_rgb(rgb)
    return ImageMetadata(width=width, height=height, faces_detected=len(faces))


def load_image_rgb(image_path: Path) -> np.ndarray:
    """Load an image file as an RGB uint8 NumPy array."""
    with Image.open(image_path) as img:
        return np.array(img.convert("RGB"), dtype=np.uint8)


def save_rgb_image(rgb: np.ndarray, output_path: Path) -> None:
    """Save an RGB uint8 NumPy array as PNG."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(rgb.astype(np.uint8), mode="RGB").save(output_path, format="PNG")


def inspect_video_file(video_path: Path) -> VideoMetadata:
    """Extract duration, FPS, frame count, and resolution using OpenCV."""
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise ValueError("Could not open video stream with OpenCV.")
    try:
        fps = float(cap.get(cv2.CAP_PROP_FPS) or 0.0)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
        duration = float(total_frames / fps) if fps > 0 else 0.0
        return VideoMetadata(
            duration_seconds=round(duration, 2),
            fps=round(fps, 2),
            total_frames=total_frames,
            width=width,
            height=height,
        )
    finally:
        cap.release()


def extract_sampled_frames(
    video_path: Path,
    output_dir: Path,
    prefix: str,
    sample_interval_seconds: float = 1.0,
    max_frames: int = 30,
) -> list[dict]:
    """Extract frames at a configurable time interval using OpenCV."""
    output_dir.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise ValueError("Could not open video file for frame extraction.")

    extracted: list[dict] = []
    try:
        fps = float(cap.get(cv2.CAP_PROP_FPS) or 0.0)
        if fps <= 0:
            fps = 25.0
        step = max(int(round(fps * sample_interval_seconds)), 1)
        frame_idx = 0
        saved = 0

        while saved < max_frames:
            ret, frame_bgr = cap.read()
            if not ret:
                break
            if frame_idx % step == 0:
                timestamp_ms = round((frame_idx / fps) * 1000.0, 1)
                frame_filename = f"{prefix}_f{frame_idx:06d}.jpg"
                frame_path = output_dir / frame_filename
                cv2.imwrite(str(frame_path), frame_bgr, [int(cv2.IMWRITE_JPEG_QUALITY), 90])

                rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
                faces = detect_faces_rgb(rgb)
                extracted.append(
                    {
                        "frame_index": frame_idx,
                        "timestamp_ms": timestamp_ms,
                        "frame_filename": frame_filename,
                        "faces_detected": len(faces),
                    }
                )
                saved += 1
            frame_idx += 1
    finally:
        cap.release()

    return extracted
