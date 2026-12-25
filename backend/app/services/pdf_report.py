"""ReportLab PDF forensic authenticity report generator."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image as RLImage,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.entities import DetectionResult, Report


def generate_pdf_report(db: Session, detection: DetectionResult) -> Report:
    """Create a downloadable PDF report for a detection record and persist metadata."""
    settings = get_settings()
    reports_dir = settings.storage_path / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)

    filename = f"report_det{detection.id}_{uuid.uuid4().hex[:8]}.pdf"
    pdf_path = reports_dir / filename

    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=A4,
        rightMargin=0.6 * inch,
        leftMargin=0.6 * inch,
        topMargin=0.6 * inch,
        bottomMargin=0.6 * inch,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "DocTitle",
        parent=styles["Heading1"],
        fontSize=19,
        textColor=colors.HexColor("#1e293b"),
        spaceAfter=6,
    )
    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=12,
        textColor=colors.HexColor("#3730a3"),
        spaceBefore=12,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "Body",
        parent=styles["BodyText"],
        fontSize=9.5,
        textColor=colors.HexColor("#334155"),
        leading=13,
    )

    elements = [
        Paragraph("Explainable Deepfake Detection System", title_style),
        Paragraph("Media Authenticity & Explainable AI Analysis Report", body_style),
        Spacer(1, 10),
    ]

    media_name = (
        detection.image.original_filename
        if detection.image
        else (detection.video.original_filename if detection.video else "N/A")
    )
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    meta_rows = [
        ["Report Field", "Value"],
        ["Detection ID", f"#{detection.id}"],
        ["Media Type", detection.media_type.upper()],
        ["Original Filename", media_name],
        ["Analysis Status", detection.status.replace("_", " ").upper()],
        ["Verdict", detection.verdict_text or "Pending / Model Not Trained"],
        [
            "Confidence Score",
            f"{detection.confidence_score * 100:.2f}%"
            if detection.confidence_score is not None
            else "N/A",
        ],
        ["Model Architecture", f"{detection.model_name} (v{detection.model_version})"],
        ["Inference Device", detection.inference_device or "N/A"],
        ["Generated At", generated_at],
    ]
    table = Table(meta_rows, colWidths=[2.0 * inch, 4.9 * inch])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e1b4b")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#f8fafc"), colors.white]),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    elements.append(table)

    elements.append(Paragraph("Analysis Summary", heading_style))
    elements.append(
        Paragraph(
            detection.summary
            or "No prediction summary is available for this record yet.",
            body_style,
        )
    )

    # Grad-CAM / Attention embedded visuals
    if detection.gradcam_explanations:
        elements.append(Paragraph("Explainable AI — Visual Attention / Grad-CAM", heading_style))
        for exp in detection.gradcam_explanations[:2]:
            overlay_path = settings.storage_path / "heatmaps" / exp.overlay_filename
            if overlay_path.is_file():
                elements.append(RLImage(str(overlay_path), width=3.4 * inch, height=2.6 * inch))
                elements.append(Spacer(1, 4))
            elements.append(
                Paragraph(
                    f"<b>Method:</b> {exp.method} | <b>Layer:</b> {exp.target_layer}<br/>"
                    f"<i>{exp.caveat_note}</i>",
                    body_style,
                )
            )
            elements.append(Spacer(1, 6))

    # SHAP embedded visual
    if detection.shap_explanations:
        elements.append(Paragraph("Explainable AI — SHAP Feature Attribution", heading_style))
        for exp in detection.shap_explanations[:1]:
            if exp.plot_filename:
                plot_path = settings.storage_path / "heatmaps" / exp.plot_filename
                if plot_path.is_file():
                    elements.append(RLImage(str(plot_path), width=5.6 * inch, height=2.5 * inch))
                    elements.append(Spacer(1, 4))
            elements.append(Paragraph(f"<i>{exp.caveat_note}</i>", body_style))

    # Video frame summary table
    if detection.media_type == "video" and detection.frames:
        elements.append(Paragraph("Video Frame-Level Analysis", heading_style))
        elements.append(
            Paragraph(
                f"Extracted: {detection.frames_extracted} | "
                f"Analyzed: {detection.frames_analyzed} | "
                f"Suspicious: {detection.suspicious_frames_count}",
                body_style,
            )
        )
        elements.append(Spacer(1, 6))
        frame_rows = [["Frame #", "Timestamp (s)", "Faces", "Prediction", "Confidence", "Flag"]]
        for frame in detection.frames[:25]:
            frame_rows.append(
                [
                    str(frame.frame_index),
                    f"{frame.timestamp_ms / 1000.0:.2f}",
                    str(frame.faces_detected),
                    (frame.prediction_label or "unclassified").upper(),
                    f"{frame.confidence_score * 100:.1f}%"
                    if frame.confidence_score is not None
                    else "N/A",
                    "SUSPICIOUS" if frame.is_suspicious else "OK",
                ]
            )
        ft = Table(frame_rows, colWidths=[0.8 * inch, 1.1 * inch, 0.7 * inch, 1.5 * inch, 1.1 * inch, 1.2 * inch])
        ft.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#312e81")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 8),
                    ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e1")),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#f8fafc"), colors.white]),
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ]
            )
        )
        elements.append(ft)

    elements.append(Paragraph("Limitations & Scientific Disclaimer", heading_style))
    disclaimer = detection.limitations_note or (
        "Automated deepfake detection models are probabilistic and subject to false positives "
        "and false negatives. Explainability visualizations highlight model attention or feature "
        "contribution rather than definitive proof of tampering."
    )
    elements.append(Paragraph(disclaimer, body_style))

    doc.build(elements)
    file_size = Path(pdf_path).stat().st_size if pdf_path.is_file() else 0

    report = Report(
        detection_id=detection.id,
        owner_id=detection.owner_id,
        report_filename=filename,
        file_size_bytes=file_size,
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return report
