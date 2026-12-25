"""Real EXIF metadata extraction and OpenCV/Pillow image forensic signal analysis.

All metrics are computed directly from actual file bytes and pixel statistics.
No synthetic forensic evidence is ever generated.
"""

from __future__ import annotations

import io
import uuid
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from PIL import ExifTags, Image, ImageChops, ImageEnhance

from app.services.media import detect_faces_rgb, load_image_rgb, save_rgb_image

EXIF_DISCLAIMER = (
    "Missing, stripped, or unavailable EXIF metadata is extremely common on images shared "
    "via social media, messaging apps, or screenshots and is NOT proof of manipulation."
)

FORENSIC_DISCLAIMER = (
    "Forensic signal metrics (Error Level Analysis, Laplacian sharpness, noise residual, "
    "and face-region sharpness ratio) are indicative computer-vision heuristics that assist "
    "human review. Compression, resizing, camera filters, or low lighting can trigger anomalies; "
    "these signals are NOT independently verified proof of tampering."
)

EDITING_SOFTWARE_KEYWORDS = (
    "photoshop",
    "gimp",
    "lightroom",
    "canva",
    "picsart",
    "snapseed",
    "facetune",
    "stable diffusion",
    "automatic1111",
    "comfyui",
    "midjourney",
    "dall-e",
    "firefly",
    "adobe",
    "affinity",
    "pixelmator",
)


def _safe_str(value: Any, max_len: int = 160) -> str | None:
    if value is None:
        return None
    if isinstance(value, bytes):
        try:
            text = value.decode("utf-8", errors="ignore").strip("\x00 ").strip()
        except Exception:
            return None
    else:
        text = str(value).strip("\x00 ").strip()
    if not text:
        return None
    return text[:max_len]


def extract_exif_metadata(image_path: Path, file_size_bytes: int | None = None) -> dict[str, Any]:
    """Extract real available EXIF / image header metadata without exposing raw GPS coords."""
    size_bytes = (
        file_size_bytes
        if file_size_bytes is not None
        else (image_path.stat().st_size if image_path.is_file() else 0)
    )

    with Image.open(image_path) as img:
        img_format = img.format or image_path.suffix.lstrip(".").upper() or "UNKNOWN"
        color_mode = img.mode
        width, height = img.size
        dpi = img.info.get("dpi")
        dpi_str = (
            f"{round(float(dpi[0]))} x {round(float(dpi[1]))}"
            if isinstance(dpi, tuple) and len(dpi) == 2
            else None
        )

        raw_exif: dict[str, Any] = {}
        gps_present = False
        try:
            exif_obj = img.getexif()
            if exif_obj:
                for tag_id, val in exif_obj.items():
                    tag_name = ExifTags.TAGS.get(tag_id, str(tag_id))
                    if tag_name == "GPSInfo":
                        gps_present = True
                        continue
                    cleaned = _safe_str(val)
                    if cleaned:
                        raw_exif[tag_name] = cleaned
        except Exception:
            raw_exif = {}

        # Also inspect safe textual info keys (e.g., PNG Software / AI tool tags)
        png_software_hint = None
        info_keys_present: list[str] = []
        for k in ("Software", "software", "Creator", "Author", "parameters", "prompt", "Comment"):
            if k in img.info:
                info_keys_present.append(k)
                val_str = _safe_str(img.info.get(k), max_len=240)
                if val_str and k.lower() in {"software", "parameters", "prompt"}:
                    png_software_hint = png_software_hint or val_str

    camera_make = raw_exif.get("Make")
    camera_model = raw_exif.get("Model")
    software = raw_exif.get("Software") or png_software_hint
    datetime_original = raw_exif.get("DateTimeOriginal")
    datetime_modified = raw_exif.get("DateTime")
    datetime_digitized = raw_exif.get("DateTimeDigitized")
    orientation = raw_exif.get("Orientation")
    color_space = raw_exif.get("ColorSpace")

    editing_software_detected = False
    matched_keyword = None
    if software:
        low = software.lower()
        for kw in EDITING_SOFTWARE_KEYWORDS:
            if kw in low:
                editing_software_detected = True
                matched_keyword = kw
                break

    tracked_fields = {
        "camera_make": camera_make,
        "camera_model": camera_model,
        "software": software,
        "datetime_original": datetime_original,
        "datetime_modified": datetime_modified,
        "datetime_digitized": datetime_digitized,
        "orientation": orientation,
        "dpi": dpi_str,
    }
    available_count = sum(1 for v in tracked_fields.values() if v is not None)
    missing_fields = [k for k, v in tracked_fields.items() if v is None]

    return {
        "status": "available" if available_count > 0 else "unavailable_or_stripped",
        "format": img_format,
        "color_mode": color_mode,
        "width": width,
        "height": height,
        "file_size_bytes": size_bytes,
        "camera_make": camera_make,
        "camera_model": camera_model,
        "software": software,
        "editing_software_detected": editing_software_detected,
        "editing_software_match": matched_keyword,
        "datetime_original": datetime_original,
        "datetime_modified": datetime_modified,
        "datetime_digitized": datetime_digitized,
        "orientation": orientation,
        "color_space": color_space,
        "dpi": dpi_str,
        "gps_tag_present": gps_present,
        "info_text_keys": info_keys_present,
        "exif_fields_found": len(raw_exif),
        "missing_fields": missing_fields,
        "raw_summary": {k: v for k, v in list(raw_exif.items())[:18]},
        "disclaimer": EXIF_DISCLAIMER,
    }


def compute_error_level_analysis(
    image_path: Path,
    output_dir: Path,
    *,
    jpeg_quality: int = 90,
) -> dict[str, Any]:
    """Compute real Error Level Analysis (ELA) heatmap via JPEG re-compression difference."""
    with Image.open(image_path) as raw:
        original = raw.convert("RGB")

    buf = io.BytesIO()
    original.save(buf, format="JPEG", quality=jpeg_quality)
    buf.seek(0)
    with Image.open(buf) as recompressed_img:
        recompressed = recompressed_img.convert("RGB")

    diff_img = ImageChops.difference(original, recompressed)
    diff_arr = np.asarray(diff_img, dtype=np.float32)

    ela_mean = float(diff_arr.mean())
    ela_std = float(diff_arr.std())
    ela_max = float(diff_arr.max())

    # Enhance visibility linearly using actual max difference (no synthetic noise)
    scale = (255.0 / ela_max) if ela_max > 0 else 1.0
    enhanced = ImageEnhance.Brightness(diff_img).enhance(min(scale, 30.0))
    ela_filename = f"ela_{uuid.uuid4().hex}.png"
    output_dir.mkdir(parents=True, exist_ok=True)
    enhanced.save(output_dir / ela_filename, format="PNG")

    return {
        "ela_filename": ela_filename,
        "jpeg_quality_reference": jpeg_quality,
        "ela_mean": round(ela_mean, 3),
        "ela_std": round(ela_std, 3),
        "ela_max": round(ela_max, 3),
    }


def _estimate_noise_residual(gray: np.ndarray) -> float:
    """Estimate high-frequency image noise level using Gaussian blur residual MAD."""
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    residual = np.abs(gray.astype(np.float32) - blurred.astype(np.float32))
    return float(np.median(residual) * 1.4826)


def compute_image_forensics(image_path: Path, heatmaps_dir: Path) -> dict[str, Any]:
    """Compute real OpenCV/Pillow forensic signal metrics and annotated visualizations."""
    rgb = load_image_rgb(image_path)
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)

    # 1. Global sharpness, noise, and edge texture metrics
    laplacian_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    noise_est = _estimate_noise_residual(gray)
    edges = cv2.Canny(gray, 100, 200)
    edge_density = float(np.count_nonzero(edges) / max(edges.size, 1))

    # 2. Face detection & annotated bounding-box visual
    faces = detect_faces_rgb(rgb)
    face_boxes_list: list[dict[str, int]] = []
    face_boxes_filename: str | None = None
    face_bg_sharpness_ratio: float | None = None

    if faces:
        annotated = rgb.copy()
        face_mask = np.zeros(gray.shape, dtype=bool)
        for idx, (x, y, w, h) in enumerate(faces):
            face_boxes_list.append({"index": idx + 1, "x": x, "y": y, "w": w, "h": h})
            face_mask[y : y + h, x : x + w] = True
            cv2.rectangle(annotated, (x, y), (x + w, y + h), (56, 189, 248), 2)
            cv2.putText(
                annotated,
                f"Face {idx + 1}",
                (x, max(y - 8, 16)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (56, 189, 248),
                2,
                cv2.LINE_AA,
            )

        heatmaps_dir.mkdir(parents=True, exist_ok=True)
        face_boxes_filename = f"face_boxes_{uuid.uuid4().hex}.png"
        save_rgb_image(annotated, heatmaps_dir / face_boxes_filename)

        # Face vs background Laplacian sharpness consistency ratio
        lap_map = cv2.Laplacian(gray, cv2.CV_64F)
        face_var = float(lap_map[face_mask].var()) if face_mask.any() else 0.0
        bg_mask = ~face_mask
        bg_var = float(lap_map[bg_mask].var()) if bg_mask.any() else 0.0
        if bg_var > 1e-6:
            face_bg_sharpness_ratio = round(face_var / bg_var, 3)

    # 3. Error Level Analysis (ELA)
    ela_info = compute_error_level_analysis(image_path, heatmaps_dir)

    # 4. Honest heuristic observations (strictly tied to measured thresholds)
    observations: list[str] = []
    if laplacian_var < 50.0:
        observations.append(
            f"Low global sharpness (Laplacian variance = {laplacian_var:.1f}): image may be blurred, "
            "low-resolution, or heavily smoothed."
        )
    if face_bg_sharpness_ratio is not None and (
        face_bg_sharpness_ratio > 3.5 or face_bg_sharpness_ratio < 0.28
    ):
        observations.append(
            f"Notable sharpness gap between detected face region and background "
            f"(ratio = {face_bg_sharpness_ratio}). This can occur with shallow depth-of-field "
            "lenses or compositing/blending."
        )
    if ela_info["ela_std"] > 12.0:
        observations.append(
            f"Elevated Error Level Analysis variance (std = {ela_info['ela_std']:.2f}): uneven "
            "compression residuals detected. Review ELA map alongside lighting and editing history."
        )
    if not faces:
        observations.append(
            "No frontal faces detected by OpenCV Haar cascade (occlusion, sunglasses, angle, or "
            "small scale can cause misses). Classification evaluates the full image."
        )
    if not observations:
        observations.append(
            "No extreme heuristic compression, blur, or face-vs-background sharpness anomalies "
            "were observed. This does not guarantee authenticity."
        )

    return {
        "sharpness_laplacian_var": round(laplacian_var, 2),
        "noise_residual_mad": round(noise_est, 3),
        "edge_density": round(edge_density, 4),
        "faces_detected": len(faces),
        "face_boxes": face_boxes_list,
        "face_boxes_filename": face_boxes_filename,
        "face_bg_sharpness_ratio": face_bg_sharpness_ratio,
        "ela": ela_info,
        "observations": observations,
        "disclaimer": FORENSIC_DISCLAIMER,
    }
