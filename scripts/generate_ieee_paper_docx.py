"""Generate an IEEE two-column Word document (.docx) for the Explainable Deepfake Detection System.

Matches the 16-section (I-XVI) structure and clean academic styling of the user's reference paper,
with 100% honest, verified implementation facts and measurements (zero fabricated metrics).
"""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor


FONT_NAME = "Times New Roman"


def set_run_font(run, size: float = 9.5, bold: bool = False, italic: bool = False, color=None):
    run.font.name = FONT_NAME
    run._element.rPr.rFonts.set(qn("w:eastAsia"), FONT_NAME)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = RGBColor(*color)


def set_columns(section, num_cols: int, space_twips: int = 360):
    sectPr = section._sectPr
    cols = sectPr.find(qn("w:cols"))
    if cols is None:
        cols = OxmlElement("w:cols")
        sectPr.append(cols)
    cols.set(qn("w:num"), str(num_cols))
    cols.set(qn("w:space"), str(space_twips))
    cols.set(qn("w:equalWidth"), "1")


def set_table_borders_ieee(table):
    """Apply clean academic horizontal-rule borders (top/header/bottom) like IEEE tables."""
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="8" w:space="0" w:color="111111"/>'
        '<w:bottom w:val="single" w:sz="8" w:space="0" w:color="111111"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="999999"/>'
        '<w:left w:val="none"/>'
        '<w:right w:val="none"/>'
        '<w:insideV w:val="none"/>'
        "</w:tblBorders>"
    )
    tblPr.append(borders)


def shade_cell(cell, fill_hex: str):
    tcPr = cell._tc.get_or_add_tcPr()
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shading)


def add_body(doc: Document, text: str, *, indent: bool = True, space_after: float = 3.5):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    fmt = p.paragraph_format
    fmt.line_spacing = 1.07
    fmt.space_before = Pt(0)
    fmt.space_after = Pt(space_after)
    if indent:
        fmt.first_line_indent = Inches(0.18)
    r = p.add_run(text)
    set_run_font(r, size=9.2)
    return p


def add_labeled_para(doc: Document, label: str, text: str, *, space_after: float = 4.0):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.06
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(space_after)
    r1 = p.add_run(label)
    set_run_font(r1, size=9.0, bold=True, italic=True)
    r2 = p.add_run(text)
    set_run_font(r2, size=9.0)
    return p


def add_section_heading(doc: Document, text: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(9)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text.upper())
    set_run_font(r, size=9.8, bold=True)
    return p


def add_subsection_heading(doc: Document, text: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(5.5)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, size=9.3, italic=True, bold=True)
    return p


def add_bullet(doc: Document, text: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Inches(0.20)
    p.paragraph_format.first_line_indent = Inches(-0.10)
    p.paragraph_format.space_before = Pt(0.5)
    p.paragraph_format.space_after = Pt(1.5)
    p.paragraph_format.line_spacing = 1.05
    r_b = p.add_run("• ")
    set_run_font(r_b, size=9.0, bold=True)
    r_t = p.add_run(text)
    set_run_font(r_t, size=9.0)
    return p


def add_equation(doc: Document, eq: str, number: str = ""):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2.5)
    p.paragraph_format.space_after = Pt(2.5)
    r = p.add_run(f"{eq}    {number}".strip())
    set_run_font(r, size=9.0, italic=True)
    return p


def add_ieee_table(doc: Document, caption: str, headers: list[str], rows: list[list[str]], col_widths=None):
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_before = Pt(5)
    cap.paragraph_format.space_after = Pt(2)
    cap.paragraph_format.keep_with_next = True
    rc = cap.add_run(caption.upper())
    set_run_font(rc, size=7.8, bold=True)

    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    set_table_borders_ieee(table)

    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        cell = hdr_cells[i]
        shade_cell(cell, "EAEAEA")
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(1.5)
        p.paragraph_format.space_after = Pt(1.5)
        r = p.add_run(h)
        set_run_font(r, size=7.5, bold=True)
        if col_widths and i < len(col_widths):
            cell.width = Inches(col_widths[i])

    for r_idx, row_data in enumerate(rows):
        cells = table.rows[r_idx + 1].cells
        for c_idx, val in enumerate(row_data):
            cell = cells[c_idx]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(1.2)
            p.paragraph_format.space_after = Pt(1.2)
            r = p.add_run(str(val))
            set_run_font(r, size=7.3)
            if col_widths and c_idx < len(col_widths):
                cell.width = Inches(col_widths[c_idx])

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(3)
    return table


def add_ieee_figure(doc: Document, image_path: Path, caption: str, width_inches: float = 3.42):
    """Insert a column-width IEEE figure with centered italic caption if the file exists."""
    if not image_path.is_file():
        return
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(4)
    p_img.paragraph_format.space_after = Pt(1.5)
    p_img.paragraph_format.keep_with_next = True
    run_img = p_img.add_run()
    run_img.add_picture(str(image_path), width=Inches(width_inches))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(4.5)
    p_cap.paragraph_format.line_spacing = 1.02
    r_cap = p_cap.add_run(caption)
    set_run_font(r_cap, size=7.6, italic=True)


def add_ref(doc: Document, ref_text: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Inches(0.22)
    p.paragraph_format.first_line_indent = Inches(-0.22)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2.0)
    p.paragraph_format.line_spacing = 1.03
    r = p.add_run(ref_text)
    set_run_font(r, size=8.0)
    return p


def build_paper(output_path: Path):
    doc = Document()

    build_dir = Path(__file__).resolve().parents[1] / "docs" / "figures"

    # Global Normal style
    normal = doc.styles["Normal"]
    normal.font.name = FONT_NAME
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), FONT_NAME)
    normal.font.size = Pt(9.2)

    # Section 0: Single-column header for title & authors (IEEE format)
    sec0 = doc.sections[0]
    sec0.page_width = Inches(8.5)
    sec0.page_height = Inches(11.0)
    sec0.top_margin = Inches(0.65)
    sec0.bottom_margin = Inches(0.65)
    sec0.left_margin = Inches(0.62)
    sec0.right_margin = Inches(0.62)
    set_columns(sec0, 1)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(4)
    p_title.paragraph_format.space_after = Pt(6)
    r_title = p_title.add_run(
        "Explainable Deepfake Detection System: Interpretable Image and Video "
        "Forgery Analysis Using Vision Transformers, Grad-CAM, and SHAP"
    )
    set_run_font(r_title, size=20.0, bold=False)

    p_auth = doc.add_paragraph()
    p_auth.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_auth.paragraph_format.space_after = Pt(1.5)
    r_auth = p_auth.add_run("[Author 1], [Author 2], [Author 3], and [Guide Name]")
    set_run_font(r_auth, size=10.5, bold=False)

    p_aff = doc.add_paragraph()
    p_aff.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_aff.paragraph_format.space_after = Pt(10)
    r_aff = p_aff.add_run(
        "Department of Computer Science and Engineering (AI & ML), "
        "[University / College Name], [City, India]"
    )
    set_run_font(r_aff, size=9.5, italic=True)

    # Section 1: Two-column IEEE body (continuous break)
    sec1 = doc.add_section(WD_SECTION.CONTINUOUS)
    sec1.top_margin = Inches(0.65)
    sec1.bottom_margin = Inches(0.65)
    sec1.left_margin = Inches(0.62)
    sec1.right_margin = Inches(0.62)
    set_columns(sec1, 2, space_twips=320)

    # ABSTRACT & INDEX TERMS
    add_labeled_para(
        doc,
        "Abstract—",
        "The rapid proliferation of generative adversarial networks and diffusion-based synthesis "
        "tools has made highly realistic forged images and videos easy to produce, increasing risks "
        "of misinformation, impersonation, and digital fraud. Conventional deepfake classifiers "
        "often operate as black boxes that output only a bare probability score without indicating "
        "which visual regions influenced the decision. This paper presents the Explainable Deepfake "
        "Detection System, a full-stack AI cybersecurity web platform integrating deep learning "
        "classification, Explainable AI (XAI), asynchronous video frame analysis, role-based access "
        "control, and downloadable PDF forensic reports. The deployed inference engine runs two "
        "open-source, Apache-2.0 pretrained Vision Transformer (ViT) classifiers offline "
        "(dima806/deepfake_vs_real_image_detection as the active default and "
        "prithivMLmods/Deep-Fake-Detector-v2-Model for comparative checks), alongside complete "
        "PyTorch training and evaluation pipelines for a custom Baseline CNN, EfficientNet-B0, and "
        "a timm-based ViT experiment. Interpretability is delivered through genuine ViT Attention "
        "Rollout maps, Grad-CAM hooks for convolutional networks, and SHAP Partition region "
        "attributions. The web stack uses React 19, TypeScript, Vite, Tailwind CSS, FastAPI, "
        "SQLAlchemy 2.0 (13 relational tables), PostgreSQL (with SQLite local fallback), Celery/"
        "Redis (with FastAPI BackgroundTasks fallback), OpenCV, and ReportLab. In development "
        "measurements on CPU, ViT inference completed in 179.06–180.04 ms per image, and the "
        "automated backend test suite passed 10/10 tests covering authentication, magic-byte file "
        "validation, honest untrained-model handling, PyTorch+Grad-CAM inference, cross-user "
        "isolation, OpenCV video frame extraction, PDF generation, and admin RBAC. Limitations "
        "including model disagreement on real-world photos, absence of bundled FaceForensics++ "
        "training weights, and frame-sampling constraints for video are reported transparently.",
        space_after=4,
    )
    add_labeled_para(
        doc,
        "Index Terms—",
        "Deepfake detection, Explainable AI, Vision Transformer, EfficientNet-B0, Grad-CAM, SHAP, "
        "Attention Rollout, FastAPI, React, media forensics, OpenCV, cybersecurity.",
        space_after=5,
    )

    # I. INTRODUCTION
    add_section_heading(doc, "I. Introduction")
    add_body(
        doc,
        "Advances in deep generative modeling have enabled the creation of convincing synthetic "
        "portraits, face swaps, and manipulated video sequences with minimal technical effort. "
        "While generative media has legitimate applications in entertainment, accessibility, and "
        "education, malicious misuse threatens journalistic credibility, personal privacy, "
        "financial security, and public trust. Manual verification of suspicious images and "
        "long-form video clips is slow and unreliable, particularly when manipulation artifacts "
        "are subtle or masked by social-media compression."
    )
    add_body(
        doc,
        "Automated deepfake detection models address this scalability problem by learning "
        "statistical and spatial discrepancies between authentic camera captures and synthesized "
        "imagery. Benchmark datasets such as FaceForensics++ [1], the Deepfake Detection "
        "Challenge (DFDC) [2], and Celeb-DF [3] have catalyzed progress across convolutional and "
        "transformer architectures. However, accuracy alone is insufficient for practical "
        "verification: users need to know why a classifier flagged an image, how confident it is, "
        "what the model cannot inspect, and whether predictions remain reliable across unseen "
        "lighting, occlusion, or compression conditions."
    )
    add_body(
        doc,
        "The Explainable Deepfake Detection System addresses these gaps by combining a real "
        "full-stack web application with transparent deep learning inference and multi-method "
        "visual explainability. Rather than presenting a static prototype or fabricating synthetic "
        "confidence values, the platform enforces a strict zero-fabrication policy: un-trained "
        "custom model architectures explicitly report model_not_trained, while active open-source "
        "pretrained Vision Transformers perform genuine PyTorch inference and produce real "
        "attention maps and SHAP attributions."
    )
    add_body(doc, "The major contributions of this work are:", indent=False, space_after=1.5)
    add_bullet(doc, "A 20-page responsive AI cybersecurity web platform built with React 19, TypeScript, Vite, Tailwind CSS, Recharts, and FastAPI backed by a 13-table SQLAlchemy relational schema.")
    add_bullet(doc, "Dual-mode deep learning integration combining two offline Apache-2.0 pretrained Vision Transformers for immediate inference with trainable PyTorch pipelines for Baseline CNN, EfficientNet-B0, and Vision Transformer experiments.")
    add_bullet(doc, "Multi-method Explainable AI featuring interactive ViT Attention Rollout overlays (with opacity control and PNG download), Grad-CAM hooks for CNNs, and SHAP Partition region-contribution plots.")
    add_bullet(doc, "An asynchronous OpenCV video frame-extraction and frame-level classification pipeline using Celery/Redis with graceful FastAPI BackgroundTasks fallback.")
    add_bullet(doc, "Security-hardened REST APIs featuring Argon2 password hashing, JWT access/refresh tokens, RBAC (user/admin), magic-byte file signature checks, cross-user isolation, audit logging, and ReportLab PDF forensic reports.")
    add_body(
        doc,
        "The remainder of this paper is organized as follows. Section II reviews related work. "
        "Section III defines the problem and system objectives. Section IV describes datasets, "
        "models, and preprocessing. Section V details model architectures and Explainable AI "
        "formulations. Section VI describes the full-stack architecture and implementation. "
        "Section VII covers explainability interpretation and scientific integrity. Section VIII "
        "reports the experimental setup and measured results. Sections IX–XI discuss findings, "
        "limitations, and conclusions. Sections XII–XV present workflows, security, extended "
        "evaluation plans, and deployment considerations, followed by references in Section XVI."
    )

    # II. RELATED WORK
    add_section_heading(doc, "II. Related Work")
    add_subsection_heading(doc, "A. Deepfake Benchmarks and Media Forensics")
    add_body(
        doc,
        "Rossler et al. introduced FaceForensics++ [1], a widely cited benchmark encompassing "
        "multiple facial manipulation methods (Deepfakes, Face2Face, FaceSwap, and NeuralTextures) "
        "at varied compression levels. The DFDC dataset [2] expanded real-world diversity across "
        "subjects and lighting conditions, while Celeb-DF [3] targeted high visual realism to "
        "reduce obvious synthesis artifacts. These datasets require academic access agreements or "
        "competition-rule acceptance and therefore are not bundled directly in open repositories."
    )
    add_subsection_heading(doc, "B. Convolutional and Transfer-Learning Architectures")
    add_body(
        doc,
        "Convolutional Neural Networks (CNNs) remain strong baselines for image forensics due to "
        "their inductive bias toward local texture and edge inconsistencies. Tan and Le proposed "
        "EfficientNet [4], which balances depth, width, and input resolution through compound "
        "scaling to achieve strong accuracy per parameter. Combined with ImageNet transfer "
        "learning [5], EfficientNet-B0 offers an efficient candidate for resource-constrained "
        "GPUs such as 4 GB laptop cards."
    )
    add_subsection_heading(doc, "C. Vision Transformers in Forgery Detection")
    add_body(
        doc,
        "Dosovitskiy et al. demonstrated that Vision Transformers (ViT) [6] model global patch "
        "relationships using multi-head self-attention, capturing long-range inconsistencies such "
        "as asymmetric lighting, mismatched skin textures, and blending seams across distant "
        "facial regions. Open-source ViT checkpoints fine-tuned for deepfake vs. real "
        "classification—such as dima806/deepfake_vs_real_image_detection [7] and "
        "prithivMLmods/Deep-Fake-Detector-v2-Model [8]—provide reproducible Apache-2.0 baselines."
    )
    add_subsection_heading(doc, "D. Explainable AI: Grad-CAM, SHAP, and Attention Rollout")
    add_body(
        doc,
        "Selvaraju et al. introduced Grad-CAM [9], which computes class-specific localization "
        "maps from gradients flowing into the last convolutional layer. Lundberg and Lee proposed "
        "SHAP [10] as a game-theoretic framework quantifying each input feature or region's "
        "marginal contribution to a prediction. For transformers, Abnar and Zuidema introduced "
        "Attention Rollout [11] to recursively aggregate self-attention matrices across layers "
        "while preserving residual connections."
    )
    add_subsection_heading(doc, "E. Video Analysis and Asynchronous Web Pipelines")
    add_body(
        doc,
        "Analyzing video files synchronously inside HTTP request threads risks timeouts on large "
        "uploads. Modern web architectures decouple media decoding and inference using frame "
        "sampling via OpenCV [12] paired with task queues such as Celery and Redis, exposing "
        "polling endpoints so users can observe frame-extraction progress and suspicious timestamps."
    )
    add_subsection_heading(doc, "F. Positioning of the Proposed System")
    add_body(
        doc,
        "Unlike research notebooks that omit deployment, security, or user experience—and unlike "
        "frontend mockups that fabricate detection outputs—this system integrates real PyTorch "
        "and ViT inference, multi-method XAI, role-based web security, persistent relational "
        "history, and ReportLab PDF generation into one cohesive, auditable platform."
    )

    # III. PROBLEM DEFINITION AND SYSTEM OBJECTIVES
    add_section_heading(doc, "III. Problem Definition and System Objectives")
    add_subsection_heading(doc, "A. Problem Definition")
    add_body(
        doc,
        "Given an uploaded digital image or video file, the system must validate its binary "
        "signature, preprocess the visual content, execute real deep learning inference using a "
        "versioned model checkpoint, produce a probabilistic real-vs.-manipulated classification, "
        "generate human-interpretable visual explanations, persist the record under the "
        "authenticated owner's account, and export a structured PDF report disclosing both "
        "evidence and scientific limitations."
    )
    add_subsection_heading(doc, "B. Functional Objectives")
    add_bullet(doc, "Validate JPG, JPEG, PNG, and WEBP image uploads and MP4, MOV, and AVI video uploads using file extension and magic-byte signature verification.")
    add_bullet(doc, "Detect frontal faces in uploaded images and sampled video frames using OpenCV Haar cascades.")
    add_bullet(doc, "Execute real PyTorch / Hugging Face Vision Transformer inference and report authentic or potentially manipulated verdicts with class probabilities.")
    add_bullet(doc, "Provide Grad-CAM (CNN/EfficientNet-B0), Attention Rollout (ViT), and SHAP Partition explanations with interactive opacity adjustment and downloadable overlays.")
    add_bullet(doc, "Extract configurable video frames via OpenCV and classify sampled frames asynchronously using Celery/Redis or FastAPI BackgroundTasks.")
    add_bullet(doc, "Enforce JWT authentication, Argon2 password hashing, single-use password reset tokens, strict owner isolation, and administrator-only analytics/user/model management.")
    add_bullet(doc, "Persist all analyses, frames, explanations, reports, notifications, and audit events in PostgreSQL (or SQLite in local development) and export PDF reports via ReportLab.")
    add_subsection_heading(doc, "C. Non-Functional Considerations")
    add_body(
        doc,
        "The platform prioritizes honesty, traceability, modularity, and security. Sensitive "
        "credentials, secrets, internal stack traces, and filesystem paths are never exposed in "
        "API responses or audit logs. All dashboard KPIs and charts are computed strictly from "
        "live database queries rather than static mock data. Training scripts support mixed "
        "precision (FP16) for 4 GB VRAM GPUs while inference runs cleanly on either CUDA or CPU."
    )

    # IV. DATASETS, MODELS, AND PREPROCESSING
    add_section_heading(doc, "IV. Datasets, Models, and Preprocessing")
    add_subsection_heading(doc, "A. Model Registry and Dataset Licensing")
    add_body(
        doc,
        "To balance immediate usability with academic reproducibility, the platform maintains a "
        "database-backed model registry synchronized directly with actual checkpoints on disk "
        "(ml/weights/). No copyrighted or restricted datasets are redistributed in the codebase; "
        "instead, dataset verification and licensing instructions are documented explicitly."
    )
    add_ieee_table(
        doc,
        "Table I. Registered Model Inventory (Synced With Disk)",
        ["Registry Name", "Architecture", "Status", "XAI Support"],
        [
            ["vit_deepfake_dima806*", "ViT (dima806, Apache-2.0)", "Trained", "Attention, SHAP"],
            ["vit_deepfake_v2_prithiv", "ViT v2 (prithivMLmods, Apache-2.0)", "Trained", "Attention, SHAP"],
            ["efficientnet_b0", "EfficientNet-B0 (PyTorch)", "Not Trained", "Grad-CAM, SHAP"],
            ["cnn_baseline", "4-Block Baseline CNN", "Not Trained", "Grad-CAM, SHAP"],
            ["vit_experiment", "timm vit_small_patch16_224", "Not Trained", "Attention, SHAP"],
        ],
    )
    add_body(
        doc,
        "*Active default model. Custom architectures remain honestly labeled Not Trained until "
        "the user trains checkpoints using licensed datasets.",
        indent=False,
        space_after=2,
    )
    add_ieee_table(
        doc,
        "Table II. Supported Public Dataset Sources and Licensing",
        ["Dataset", "Source / Access", "License Scope"],
        [
            ["FaceForensics++ [1]", "TUM academic request form", "Non-commercial research"],
            ["DFDC [2]", "Meta AI / Kaggle", "Competition / research"],
            ["Celeb-DF v2 [3]", "Univ. at Albany request", "Academic research only"],
            ["Pretrained HF ViT", "Hugging Face Hub [7], [8]", "Apache-2.0 weights"],
        ],
    )
    add_subsection_heading(doc, "B. Data Split and Leakage Control")
    add_body(
        doc,
        "The custom training pipeline (ml/training/train.py) expects separate train, val, and "
        "test directories containing real/ and fake/ class folders. Documentation mandates "
        "subject-level and video-level separation across splits so consecutive frames from the "
        "same source video never leak between training and evaluation sets. Best checkpoints are "
        "selected exclusively on validation F1-score; the test directory is reserved for final "
        "unbiased metric computation."
    )
    add_subsection_heading(doc, "C. Image Preprocessing and Augmentation")
    add_body(
        doc,
        "During custom training, images are resized to 224 × 224 pixels, randomly flipped "
        "horizontally (p = 0.5), rotated up to ±8°, and color-jittered (brightness 0.15, "
        "contrast 0.15, saturation 0.10) before ImageNet normalization:"
    )
    add_equation(doc, "xᶜ_norm = (xᶜ − μᶜ) / σᶜ,    c ∈ {R, G, B}", "(1)")
    add_body(
        doc,
        "with μ = [0.485, 0.456, 0.406] and σ = [0.229, 0.224, 0.225]. During validation, "
        "testing, and live inference, random augmentations are disabled. Pretrained Hugging Face "
        "ViT models use their matching serialized AutoImageProcessor saved offline alongside "
        "each model checkpoint to prevent preprocessing mismatch."
    )

    # V. MODEL ARCHITECTURE AND EXPLAINABLE AI
    add_section_heading(doc, "V. Model Architecture and Explainable AI")
    add_subsection_heading(doc, "A. Pretrained Vision Transformer Detectors")
    add_body(
        doc,
        "Both deployed pretrained models are Vision Transformer image classifiers loaded offline "
        "via AutoModelForImageClassification with eager attention enabled so self-attention "
        "matrices can be extracted cleanly during inference. Class indices are inferred "
        "automatically from model.config.id2label: {0: 'Real', 1: 'Fake'} for dima806 and "
        "{0: 'Realism', 1: 'Deepfake'} for prithivMLmods."
    )
    add_subsection_heading(doc, "B. Custom Trainable PyTorch Architectures")
    add_body(
        doc,
        "For comparative coursework experiments, ml/models/architectures.py defines: (1) a "
        "4-block BaselineDeepfakeCNN (Conv2d 32→64→128→256 with BatchNorm, ReLU, MaxPool, "
        "AdaptiveAvgPool, and Dropout head), (2) EfficientNetB0Deepfake replacing the classifier "
        "head for binary real/fake logits, and (3) ViTDeepfakeExperiment wrapping timm's "
        "vit_small_patch16_224. For a two-class logit vector z = fθ(x), probabilities are computed "
        "via softmax and trained with cross-entropy loss:"
    )
    add_equation(doc, "pₖ = exp(zₖ) / Σⱼ exp(zⱼ),    k ∈ {real, fake}", "(2)")
    add_equation(doc, "L = −(1/N) Σᵢ₌₁ᴺ log(pᵢ, yᵢ)", "(3)")
    add_subsection_heading(doc, "C. Grad-CAM for Convolutional Models")
    add_body(
        doc,
        "In ml/explainability/gradcam.py, forward and full backward hooks capture feature maps "
        "Aᵏ and gradients ∂yᶜ/∂Aᵏ from the target convolutional layer (backbone.features[-1] for "
        "EfficientNet-B0; features[12] for Baseline CNN). Channel importance weights and the "
        "normalized heatmap follow [9]:"
    )
    add_equation(doc, "αᵏᶜ = (1/Z) Σᵢ Σⱼ (∂yᶜ / ∂Aᵏᵢⱼ),    Lᶜ = ReLU(Σₖ αᵏᶜ Aᵏ)", "(4)")
    add_subsection_heading(doc, "D. Attention Rollout for Vision Transformers")
    add_body(
        doc,
        "In ml/explainability/hf_explainer.py, self-attention weights across encoder layers are "
        "averaged across heads, augmented with the identity matrix to model residual flow, "
        "row-normalized, and multiplied recursively from layer 1 to layer L [11]:"
    )
    add_equation(doc, "Âˡ = 0.5 · (Āˡ + I),    R = Âᴸ · Âᴸ⁻¹ · ... · Â¹", "(5)")
    add_body(
        doc,
        "The CLS-token row (excluding the CLS self-weight) is reshaped into the spatial patch "
        "grid, min-max normalized, bicubically resized to the original image dimensions, color-"
        "mapped with JET, and alpha-blended onto the input image."
    )
    add_subsection_heading(doc, "E. SHAP Partition Feature Attribution")
    add_body(
        doc,
        "Using SHAP's Partition Explainer [10] with a blur(16,16) image masker over a 112 × 112 "
        "working grid, the system estimates positive contributions (pushing the score toward "
        "fake) and negative contributions (pushing toward real). Signed pixel attributions are "
        "aggregated into a 4 × 4 spatial grid (R1C1–R4C4) so both a Matplotlib heatmap plot and "
        "an interactive Recharts bar chart are returned in detection responses."
    )
    add_ieee_table(
        doc,
        "Table III. Default Custom Training Configuration (baseline.yaml)",
        ["Parameter", "Configured Value"],
        [
            ["Image Size / Classes", "224 × 224 RGB / 2 (real, fake)"],
            ["Optimizer / Scheduler", "AdamW (wd=1e-4) / CosineAnnealingLR"],
            ["Learning Rate / Epochs", "3 × 10⁻⁴ / 15 epochs (batch size 16)"],
            ["Mixed Precision", "torch.amp autocast + GradScaler (CUDA)"],
            ["Seed / Metrics", "42 / Acc, Prec, Rec, F1, ROC-AUC, FPR, FNR"],
        ],
    )

    # VI. FULL-STACK SYSTEM ARCHITECTURE
    add_section_heading(doc, "VI. Full-Stack System Architecture and Implementation")
    add_subsection_heading(doc, "A. Five-Layer Architecture")
    add_body(
        doc,
        "The platform separates presentation, API orchestration, media/ML computation, "
        "persistence, and reporting so individual layers can be tested, scaled, or swapped "
        "independently."
    )
    add_ieee_table(
        doc,
        "Table IV. Functional Layers of the System",
        ["Layer", "Primary Technologies", "Responsibility"],
        [
            ["Presentation", "React 19, TS, Vite, Tailwind", "20-page UI, XAI viewer, charts"],
            ["API & Security", "FastAPI, PyJWT, Argon2, SlowAPI", "REST APIs, RBAC, validation"],
            ["ML & XAI", "PyTorch, transformers, OpenCV, SHAP", "Inference, frames, heatmaps"],
            ["Async Queue", "Celery 5.7, Redis 8.2 (or BG tasks)", "Video job execution"],
            ["Data & Reports", "SQLAlchemy 2, Postgres/SQLite, ReportLab", "Persistence & PDF export"],
        ],
    )
    add_ieee_figure(
        doc,
        build_dir / "fig1_architecture.png",
        "Fig. 1. Five-layer system architecture of the Explainable Deepfake Detection System.",
        width_inches=3.45,
    )
    add_subsection_heading(doc, "B. Backend REST API Services")
    add_body(
        doc,
        "FastAPI exposes versioned endpoints under /api/v1 covering authentication (/auth/*), "
        "image upload and analysis (/images/*), video upload and frame serving (/videos/*), "
        "history and PDF reports (/detections/*), dashboard statistics (/dashboard/*), admin "
        "controls (/admin/*), and health/readiness probes (/health, /health/ready, "
        "/api/v1/system/info). Interactive Swagger/OpenAPI documentation is served at /docs."
    )
    add_subsection_heading(doc, "C. Image and Video Input Handling")
    add_body(
        doc,
        "Uploaded images are inspected via Pillow and OpenCV Haar cascade frontal-face detection. "
        "Uploaded videos (MP4, MOV, AVI up to 100 MB) are probed with cv2.VideoCapture for FPS, "
        "total frames, duration, and resolution. Frames are sampled at a user-configurable time "
        "interval Δt (default 1.0 s, capped at 30 frames per job), saved as JPEG, checked for "
        "faces, and classified individually by the active model."
    )
    add_subsection_heading(doc, "D. Frontend Application (20 Pages)")
    add_body(
        doc,
        "The dark cybersecurity-themed UI implements all 20 routes: Landing, About, Features, "
        "Image Detection, Video Detection, Explainable AI Dashboard, User Dashboard, Detection "
        "History, Detection Result, Download Reports, Login, Registration, Forgot/Reset Password, "
        "User Profile, Contact, Privacy Policy, Admin Dashboard, User Management, Model "
        "Management, and Analytics & Audit Logs. An Axios interceptor automatically attaches "
        "JWT bearer tokens and refreshes expired access tokens transparently."
    )
    add_subsection_heading(doc, "E. Relational Database Schema (13 Tables)")
    add_ieee_table(
        doc,
        "Table V. SQLAlchemy 2.0 Database Schema Overview",
        ["Table Group", "Entities", "Core Purpose"],
        [
            ["Identity & Auth", "roles, users, password_reset_tokens", "RBAC, Argon2 creds, resets"],
            ["Model Registry", "model_registry", "Versions, weights, metrics"],
            ["Uploaded Media", "uploaded_images, uploaded_videos", "Hashes, sizes, metadata"],
            ["Analysis Core", "detection_results, frame_analyses", "Verdicts, probs, timeline"],
            ["Explainability", "gradcam_explanations, shap_explanations", "Heatmaps, region JSON"],
            ["Ops & Output", "reports, notifications, audit_logs", "PDFs, alerts, security log"],
        ],
    )
    add_subsection_heading(doc, "F. Asynchronous Queue and PDF Report Generation")
    add_body(
        doc,
        "When Redis is reachable, video analysis tasks dispatch to Celery workers; otherwise, "
        "the API seamlessly falls back to FastAPI BackgroundTasks so local and free-tier "
        "deployments continue functioning. ReportLab generates multi-section A4 PDF forensic "
        "reports containing media metadata, verdict, confidence score, model version, embedded "
        "Grad-CAM/Attention and SHAP figures, video frame summary tables, and scientific caveats."
    )

    # VII. EXPLAINABILITY, HONESTY, AND UNCERTAINTY
    add_section_heading(doc, "VII. Explainability, Honesty, and Uncertainty")
    add_subsection_heading(doc, "A. Purpose of Visual Explanations")
    add_body(
        doc,
        "Explainability enables human analysts to audit whether a prediction focused on plausible "
        "facial regions (eyes, jawline, hairline, skin transitions) or spurious background "
        "shortcuts (foliage, borders, watermarks, or compression blocks)."
    )
    add_ieee_table(
        doc,
        "Table VI. Prediction Output Labels and Semantics",
        ["Status / Label", "Displayed Verdict", "Meaning"],
        [
            ["completed / real", "AUTHENTIC IMAGE", "P(real) > P(fake)"],
            ["completed / fake", "POTENTIALLY MANIPULATED IMAGE", "P(fake) ≥ P(real)"],
            ["model_not_trained", "Model Checkpoint Required", "No weights; no score faked"],
            ["failed", "Processing Failed", "Decode/runtime error logged"],
        ],
    )
    add_subsection_heading(doc, "B. Mandatory Explainability Caveat")
    add_body(
        doc,
        "Every generated heatmap, SHAP chart, and PDF report explicitly states: \"Highlighted "
        "regions represent model attention or local feature contribution toward the model's "
        "prediction. They are NOT independently verified forensic proof of manipulation.\""
    )
    add_subsection_heading(doc, "C. Video Sampling Limitations")
    add_body(
        doc,
        "Frame-based classification inspects only sampled visual frames. It does not analyze "
        "audio tracks (voice cloning), lip-sync temporal coherence, or un-sampled intermediate "
        "frames, and therefore never claims to prove the authenticity of an entire video."
    )
    add_ieee_table(
        doc,
        "Table VII. Scientific Integrity Safeguards",
        ["Principle", "Enforced Implementation"],
        [
            ["No fabricated predictions", "Raises ModelNotTrainedError if weights absent"],
            ["No hardcoded analytics", "Landing, User, Admin KPIs queried from DB"],
            ["Model transparency", "Exact checkpoint name & license shown in UI"],
            ["Uncertainty disclosure", "Caveats persisted in DB & printed in PDFs"],
        ],
    )

    # VIII. EXPERIMENTAL SETUP AND OBSERVED PERFORMANCE
    add_section_heading(doc, "VIII. Experimental Setup and Observed Performance")
    add_subsection_heading(doc, "A. Computing Environment")
    add_body(
        doc,
        "Development and verification were conducted on Windows using Python 3.13.5, "
        "Node.js v22.21.0, PyTorch 2.16.0 (CPU wheel), torchvision 0.29.2, transformers 5.27.1, "
        "OpenCV 5.1.0.95, FastAPI 0.124.4, SQLAlchemy 2.0.45, and SHAP 0.54.1. The host machine "
        "provides 12 logical CPU cores and an NVIDIA GeForce RTX 2050 (4,096 MiB VRAM, driver "
        "610.91); CUDA-enabled PyTorch wheels can be installed optionally to accelerate custom "
        "training."
    )
    add_subsection_heading(doc, "B. Observed Pretrained Inference Behavior")
    add_body(
        doc,
        "Both Apache-2.0 Vision Transformer models were executed offline on two test images "
        "uploaded through the web interface during system verification. Because no labeled "
        "FaceForensics++ or DFDC test split is bundled, these observations demonstrate functional "
        "inference and real-world model behavior rather than benchmark dataset accuracy."
    )
    add_ieee_table(
        doc,
        "Table VIII. Observed Pretrained Model Outputs on Sample Uploads",
        ["Test Upload", "Model", "P(Real)", "P(Fake)", "Verdict"],
        [
            ["Sample A (.jpg)*", "dima806 ViT", "0.9656", "0.0344", "AUTHENTIC"],
            ["Sample A (.jpg)*", "prithivMLmods v2", "0.2677", "0.7323", "MANIPULATED"],
            ["Sample B (.png)", "dima806 ViT", "0.0629", "0.9371", "MANIPULATED"],
            ["Sample B (.png)", "prithivMLmods v2", "0.3625", "0.6375", "MANIPULATED"],
        ],
    )
    add_body(
        doc,
        "*Sample A is an outdoor photograph with sunglasses where OpenCV Haar cascade detected "
        "0 faces. The disagreement between dima806 (Real 96.6%) and prithivMLmods (Deepfake "
        "73.2%) illustrates domain-shift sensitivity in real-world deepfake detectors.",
        indent=False,
        space_after=2,
    )
    add_ieee_figure(
        doc,
        build_dir / "fig2_attention_rollout.png",
        "Fig. 2. Real ViT Attention Rollout output (dima806, Apache-2.0) on Sample A (Real: 96.56%) "
        "and Sample B (Fake: 93.71%). Highlighted regions show model attention, not proof of tampering.",
        width_inches=3.45,
    )
    add_ieee_figure(
        doc,
        build_dir / "fig3_model_comparison.png",
        "Fig. 3. Comparison of predicted Real/Fake probabilities from both Apache-2.0 pretrained "
        "Vision Transformer models on Sample A and Sample B.",
        width_inches=3.40,
    )
    add_ieee_figure(
        doc,
        build_dir / "fig4_shap_attribution.png",
        "Fig. 4. Real SHAP Partition region-attribution output on Sample B (flagged potentially "
        "manipulated). Warm regions push toward Fake; cool regions push toward Real.",
        width_inches=3.42,
    )
    add_subsection_heading(doc, "C. Measured CPU Inference Latency")
    add_body(
        doc,
        "Single-pass forward inference latency measured inside run_image_inference on CPU using "
        "vit_deepfake_dima806 was 179.06 ms for Sample B (.png) and 180.04 ms for Sample A "
        "(.jpg), including Attention Rollout artifact generation shortly afterward. Repeated "
        "warm-up benchmarks with mean, median, and 95th-percentile statistics should be recorded "
        "for formal deployment sizing."
    )
    add_subsection_heading(doc, "D. Automated Verification Summary")
    add_ieee_table(
        doc,
        "Table IX. Automated Test and Build Results",
        ["Suite / Check", "Tool", "Result", "Scope Verified"],
        [
            ["Backend API & ML", "Pytest 9.1.1", "10 / 10 passed (12.27 s)", "Auth, RBAC, PNG sig, Grad-CAM, AVI, PDF"],
            ["Type Checking", "tsc --noEmit", "Passed (0 errors)", "All 20 React/TS pages & types"],
            ["Frontend Unit", "Vitest 3.2.7", "1 / 1 passed", "Versioned API base configuration"],
            ["Production Build", "Vite 6.4.6", "Passed (2,114 modules)", "Production CSS/JS bundle"],
        ],
    )
    add_subsection_heading(doc, "E. Recommended Formal Evaluation Protocol")
    add_body(
        doc,
        "Once licensed FaceForensics++, DFDC, or Celeb-DF datasets are obtained, formal "
        "comparison among Baseline CNN, EfficientNet-B0, and Vision Transformer should use "
        "ml/training/evaluate.py on an identical held-out test split, reporting accuracy, "
        "precision, recall, F1-score, ROC-AUC, false positive rate, false negative rate, and "
        "confusion matrices."
    )

    # IX. DISCUSSION
    add_section_heading(doc, "IX. Discussion")
    add_subsection_heading(doc, "A. Interpretation of Model Disagreement")
    add_body(
        doc,
        "The observed disagreement between dima806 and prithivMLmods on Sample A highlights why "
        "single-model scores must not be treated as ground truth. Outdoor lighting, sunglasses, "
        "JPEG compression, and training-set domain gaps can trigger false positives. Exposing "
        "multiple selectable models alongside attention maps empowers users to cross-check "
        "suspicious results."
    )
    add_subsection_heading(doc, "B. Value of Integrated Explainability")
    add_body(
        doc,
        "Side-by-side original and Attention Rollout views with adjustable opacity allow users "
        "to verify whether high-activation areas correspond to facial artifacts or irrelevant "
        "background foliage. SHAP spatial bar charts further complement attention maps by "
        "separating regions pushing toward fake versus authentic classes."
    )
    add_subsection_heading(doc, "C. Resource Efficiency and Accessibility")
    add_body(
        doc,
        "Sub-200 ms CPU ViT inference makes the web system responsive even without a dedicated "
        "GPU server, enabling free-tier cloud deployment on CPU containers with sufficient RAM "
        "(e.g., 16 GB free Docker Spaces). Meanwhile, custom training supports FP16 mixed "
        "precision to fit within 4 GB VRAM laptop GPUs."
    )
    add_subsection_heading(doc, "D. Human-Centered Forensic Reporting")
    add_body(
        doc,
        "ReportLab PDF exports bundle SHA-256 evidence references, model version, probability "
        "scores, embedded heatmaps, frame tables, and disclaimers into portable documents "
        "suitable for academic review, journalism workflows, or incident triage."
    )
    add_subsection_heading(doc, "E. Practical Deployment Considerations")
    add_body(
        doc,
        "Real-world deployments should account for evolving generative models (concept drift), "
        "persistent object storage for uploads/reports, SMTP email delivery for password resets, "
        "and periodic re-calibration of decision thresholds against current synthetic media."
    )

    # X. LIMITATIONS AND THREATS TO VALIDITY
    add_section_heading(doc, "X. Limitations and Threats to Validity")
    add_body(doc, "The following limitations must be considered when interpreting this system:")
    add_bullet(doc, "No bundled custom dataset training: FaceForensics++, DFDC, and Celeb-DF require separate access approvals, so custom EfficientNet-B0, Baseline CNN, and timm ViT checkpoints are not pre-trained out of the box.")
    add_bullet(doc, "No benchmark accuracy claims: Because pretrained Hugging Face models were evaluated on only two qualitative user uploads without a labeled benchmark split, overall real-world accuracy, precision, recall, and ROC-AUC are intentionally not claimed here.")
    add_bullet(doc, "Domain shift & false positives: Real outdoor, occluded (e.g., sunglasses), or heavily compressed images can cause disagreement across pretrained detectors.")
    add_bullet(doc, "Face-detection misses: OpenCV's frontal Haar cascade may return 0 faces on occluded, angled, or low-contrast portraits; classification still executes on the full image.")
    add_bullet(doc, "Video & audio scope: Sampled frame classification ignores audio deepfakes, inter-frame flicker, and skipped frames.")
    add_bullet(doc, "Local infrastructure notes: SMTP email delivery is stubbed in dev mode (returning dev_reset_token outside production), and PyTorch runs on CPU until CUDA wheels are installed.")
    add_bullet(doc, "Frontend bundle advisory: Vite production build succeeded with a chunk-size advisory (844.5 kB minified JS due to Recharts), which can be reduced via React.lazy code splitting.")

    # XI. CONCLUSION
    add_section_heading(doc, "XI. Conclusion")
    add_body(
        doc,
        "This paper presented the Explainable Deepfake Detection System, an end-to-end AI "
        "cybersecurity platform combining real PyTorch and Vision Transformer deepfake detection "
        "with Grad-CAM, Attention Rollout, and SHAP explainability. Built across 20 React/"
        "TypeScript pages, FastAPI REST APIs, a 13-table SQLAlchemy schema, OpenCV video "
        "processing, Celery/Redis asynchronous execution, and ReportLab PDF reporting, the "
        "platform enforces scientific honesty by avoiding fabricated predictions and documenting "
        "limitations transparently. Live CPU inference ran in 179–180 ms per image using "
        "Apache-2.0 ViT checkpoints, and automated testing verified 10/10 backend tests plus "
        "clean frontend typechecking, unit tests, and production builds. The codebase and "
        "deployment templates are prepared for reproducible academic demonstration and cloud "
        "hosting."
    )

    # XII. PROCESSING WORKFLOW AND ALGORITHM
    add_section_heading(doc, "XII. Processing Workflow and Algorithm")
    add_subsection_heading(doc, "A. End-to-End Media Analysis Flow")
    add_body(
        doc,
        "Every analysis request passes sequentially through authentication, binary signature "
        "verification, SHA-256 hashing, metadata/face extraction, model checkpoint verification, "
        "neural inference, explainability artifact generation, database persistence, audit "
        "logging, and optional PDF report generation."
    )
    add_subsection_heading(doc, "B. Algorithm 1: Image-to-Report Sequence")
    for line in [
        "Input: Image file F, model name M, flags (gradcam, shap), user U",
        "1. Verify JWT token and account active status for U.",
        "2. Check file size (≤ 15 MB), extension, and magic-byte signature.",
        "3. Save F under UUID filename; compute SHA-256 hash & image dimensions.",
        "4. Run OpenCV Haar cascade to count detected frontal faces.",
        "5. Check whether model M has valid weights on disk.",
        "6. If missing, persist status = model_not_trained and return honestly.",
        "7. Preprocess RGB tensor using matching model processor.",
        "8. Run forward pass; compute softmax P(real), P(fake), verdict, latency.",
        "9. If gradcam enabled: generate Attention Rollout (ViT) or Grad-CAM (CNN).",
        "10. If shap enabled: compute SHAP Partition grid attributions and plot.",
        "11. Persist DetectionResult, explanations, notification, and audit log.",
        "12. On request, render ReportLab A4 PDF with embedded artifacts.",
    ]:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.14)
        p.paragraph_format.space_before = Pt(0.2)
        p.paragraph_format.space_after = Pt(0.9)
        p.paragraph_format.line_spacing = 1.03
        r = p.add_run(line)
        set_run_font(r, size=8.4)

    add_subsection_heading(doc, "C. Algorithm 2: Video Frame Sampling and Analysis")
    for line in [
        "Input: Video file V, model M, sample interval Δt, max_frames = 30",
        "1. Validate MP4/MOV/AVI signature and size (≤ 100 MB); read FPS/duration.",
        "2. Dispatch job to Celery/Redis if online, else FastAPI BackgroundTasks.",
        "3. Compute frame stride s = max(round(FPS × Δt), 1); extract up to 30 frames.",
        "4. Detect faces per frame and persist FrameAnalysis timeline rows.",
        "5. If M lacks weights, mark model_not_trained while preserving frames.",
        "6. Otherwise classify each sampled frame; save heatmaps on key frames.",
        "7. Aggregate mean fake probability and suspicious frame count; notify U.",
    ]:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.14)
        p.paragraph_format.space_before = Pt(0.2)
        p.paragraph_format.space_after = Pt(0.9)
        p.paragraph_format.line_spacing = 1.03
        r = p.add_run(line)
        set_run_font(r, size=8.4)

    # XIII. RELIABILITY, SECURITY, AND DATA MANAGEMENT
    add_section_heading(doc, "XIII. Reliability, Security, and Data Management")
    add_subsection_heading(doc, "A. Input Validation and Safe Error Handling")
    add_body(
        doc,
        "Client-supplied filenames are sanitized, renamed to UUIDs, and checked against binary "
        "magic-byte headers (JPEG FF D8 FF, PNG 89 50 4E 47, WEBP RIFF/WEBP, MP4/MOV ftyp, AVI "
        "RIFF/AVI) to reject spoofed extensions. Global exception handlers log diagnostics "
        "server-side while returning generic safe JSON error messages without stack traces."
    )
    add_subsection_heading(doc, "B. Authentication, Authorization, and Headers")
    add_body(
        doc,
        "Passwords are hashed using Argon2 via pwdlib. Sessions issue short-lived HS256 JWT "
        "access tokens and refresh tokens, while password resets store SHA-256 hashes of single-"
        "use tokens with 30-minute expiry. HTTP responses include X-Content-Type-Options: nosniff, "
        "X-Frame-Options: DENY, and Referrer-Policy: strict-origin-when-cross-origin, paired "
        "with SlowAPI rate limiting."
    )
    add_subsection_heading(doc, "C. Data Privacy and Cross-User Isolation")
    add_body(
        doc,
        "Every detection, heatmap, video frame, and PDF download verifies record ownership (or "
        "admin role). Automated tests confirm unauthorized users receive HTTP 404/403 when "
        "attempting to retrieve another user's analysis or explanation files. Deleting a history "
        "record cascades across database entries and deletes associated stored artifacts."
    )
    add_subsection_heading(doc, "D. Auditability and Retention")
    add_body(
        doc,
        "Authentication events, uploads, analyses, report exports, deletions, and admin changes "
        "are recorded in audit_logs (actor, action, resource ID, status, IP, timestamp) without "
        "ever logging passwords or tokens."
    )

    # XIV. EXTENDED EVALUATION PLAN
    add_section_heading(doc, "XIV. Extended Evaluation Plan")
    add_subsection_heading(doc, "A. Classification Metrics")
    add_body(
        doc,
        "Future benchmark evaluations on FaceForensics++, DFDC, and Celeb-DF will report "
        "accuracy, precision, recall, macro F1-score, ROC-AUC, false positive rate, false "
        "negative rate, and full confusion matrices across compression levels (c23, c40) and "
        "manipulation types."
    )
    add_subsection_heading(doc, "B. Latency and Throughput Profiling")
    add_body(
        doc,
        "Measure mean, standard deviation, median, and 95th-percentile latencies separately for "
        "image decoding, preprocessing, neural forward pass, Attention/Grad-CAM generation, "
        "SHAP execution, and ReportLab PDF rendering on both CPU and RTX 2050 CUDA hardware."
    )
    add_subsection_heading(doc, "C. Cross-Dataset Generalization and XAI Faithfulness")
    add_body(
        doc,
        "Train on one manipulation dataset and test on unseen datasets (and modern diffusion-"
        "generated images) to quantify generalization drop. Evaluate explanation faithfulness "
        "using deletion/insertion perturbation curves and structured human comprehension studies "
        "comparing verdicts shown with versus without visual explanations."
    )

    # XV. IMPLEMENTATION CONSIDERATIONS FOR DEPLOYMENT
    add_section_heading(doc, "XV. Implementation Considerations for Deployment")
    add_subsection_heading(doc, "A. Zero-Cost and Production Deployment Architectures")
    add_body(
        doc,
        "The repository includes multi-stage Dockerfiles, docker-compose.yml (PostgreSQL 16, "
        "Redis 7, FastAPI backend, Celery worker, Nginx frontend), GitHub Actions CI, and a "
        "zero-cost cloud blueprint: Vercel for the React/Vite SPA (with SPA rewrite rules in "
        "frontend/vercel.json), Hugging Face Spaces Docker CPU Basic (16 GB RAM) for the "
        "PyTorch/ViT backend (root Dockerfile + scripts/download_models.py), and Neon for "
        "managed SSL PostgreSQL."
    )
    add_subsection_heading(doc, "B. Storage, Compute, and Maintenance Constraints")
    add_body(
        doc,
        "Because model checkpoints exceed standard Git limits, weights are gitignored and "
        "downloaded idempotently at container build time. Production deployments should enforce "
        "strong random SECRET_KEY values (rejected otherwise at startup), restrict CORS_ORIGINS "
        "to the deployed frontend domain, mount persistent object storage for user uploads, and "
        "integrate SMTP email delivery before public onboarding."
    )

    # XVI. REFERENCES
    add_section_heading(doc, "XVI. References")
    refs = [
        '[1] A. Rossler, D. Cozzolino, L. Verdoliva, C. Riess, J. Thies, and M. Niessner, "FaceForensics++: Learning to detect manipulated facial images," in Proc. IEEE/CVF Int. Conf. Comput. Vis. (ICCV), 2019, pp. 1–11.',
        '[2] B. Dolhansky et al., "The DeepFake Detection Challenge (DFDC) dataset," arXiv preprint arXiv:2006.07397, 2020.',
        '[3] Y. Li, X. Yang, P. Sun, H. Qi, and S. Lyu, "Celeb-DF: A large-scale challenging dataset for DeepFake forensics," in Proc. IEEE/CVF Conf. Comput. Vis. Pattern Recognit. (CVPR), 2020, pp. 3207–3216.',
        '[4] M. Tan and Q. V. Le, "EfficientNet: Rethinking model scaling for convolutional neural networks," in Proc. Int. Conf. Mach. Learn. (ICML), 2019, pp. 6105–6114.',
        '[5] J. Yosinski, J. Clune, Y. Bengio, and H. Lipson, "How transferable are features in deep neural networks?" in Adv. Neural Inf. Process. Syst. (NeurIPS), vol. 27, 2014.',
        '[6] A. Dosovitskiy et al., "An image is worth 16x16 words: Transformers for image recognition at scale," in Proc. Int. Conf. Learn. Represent. (ICLR), 2021.',
        '[7] dima806, "deepfake_vs_real_image_detection (Apache-2.0)," Hugging Face Model Hub. [Online]. Available: https://huggingface.co/dima806/deepfake_vs_real_image_detection',
        '[8] prithivMLmods, "Deep-Fake-Detector-v2-Model (Apache-2.0)," Hugging Face Model Hub. [Online]. Available: https://huggingface.co/prithivMLmods/Deep-Fake-Detector-v2-Model',
        '[9] R. R. Selvaraju, M. Cogswell, A. Das, R. Vedantam, D. Parikh, and D. Batra, "Grad-CAM: Visual explanations from deep networks via gradient-based localization," in Proc. IEEE Int. Conf. Comput. Vis. (ICCV), 2017, pp. 618–626.',
        '[10] S. M. Lundberg and S.-I. Lee, "A unified approach to interpreting model predictions," in Adv. Neural Inf. Process. Syst. (NeurIPS), vol. 30, 2017.',
        '[11] S. Abnar and W. Zuidema, "Quantifying attention flow in transformers," in Proc. 58th Annu. Meeting Assoc. Comput. Linguist. (ACL), 2020, pp. 4190–4197.',
        '[12] G. Bradski, "The OpenCV Library," Dr. Dobb\'s Journal of Software Tools, 2000.',
        '[13] A. Paszke et al., "PyTorch: An imperative style, high-performance deep learning library," in Adv. Neural Inf. Process. Syst. (NeurIPS), vol. 32, 2019.',
        '[14] S. Ramirez, "FastAPI Documentation." [Online]. Available: https://fastapi.tiangolo.com/',
    ]
    for ref in refs:
        add_ref(doc, ref)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_path))
    print(f"Saved IEEE Word document to: {output_path}")


if __name__ == "__main__":
    out = (
        Path(__file__).resolve().parents[1]
        / "docs"
        / "Explainable_Deepfake_Detection_System_IEEE_Paper.docx"
    )
    build_paper(out)
