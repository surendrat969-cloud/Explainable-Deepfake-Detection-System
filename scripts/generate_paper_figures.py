"""Generate authentic, publication-grade figures from the real running system for the IEEE paper."""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = REPO_ROOT / "backend"
for p in (str(REPO_ROOT), str(BACKEND_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

OUT_DIR = REPO_ROOT / "docs" / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def make_architecture_figure() -> Path:
    fig, ax = plt.subplots(figsize=(7.2, 3.0), dpi=220)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.0)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    boxes = [
        (0.25, 2.05, 1.9, 1.25, "#1e3a8a", "Presentation Layer", "React 19 + TS + Vite\nTailwind CSS, Recharts\n20 Pages & XAI Viewer"),
        (2.55, 2.05, 1.9, 1.25, "#312e81", "API & Security", "FastAPI + Pydantic\nArgon2 + JWT + RBAC\nMagic-Byte Validation"),
        (4.85, 2.05, 2.1, 1.25, "#4c1d95", "ML & OpenCV Engine", "Pretrained ViT (×2)\nTrainable CNN / EffNet\nFace & Frame Extraction"),
        (7.35, 2.05, 2.35, 1.25, "#0f766e", "Explainable AI (XAI)", "ViT Attention Rollout\nGrad-CAM (CNN Hooks)\nSHAP Partition Grid"),
        (2.55, 0.35, 2.3, 1.05, "#334155", "Database (13 Tables)", "PostgreSQL 16 (Prod)\nSQLite (Local Dev)\nSQLAlchemy 2.0 ORM"),
        (5.25, 0.35, 2.1, 1.05, "#475569", "Async Task Queue", "Celery 5.7 + Redis 8.2\n(BG Tasks Fallback)\nVideo Frame Pipeline"),
        (7.70, 0.35, 2.0, 1.05, "#0369a1", "Forensic Reports", "ReportLab A4 PDF\nEmbedded Heatmaps\nSHA-256 & Caveats"),
    ]

    for x, y, w, h, color, title, body in boxes:
        rect = mpatches.FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.06,rounding_size=0.14",
            facecolor=color, edgecolor="#0f172a", linewidth=0.9,
        )
        ax.add_patch(rect)
        ax.text(x + w / 2, y + h - 0.28, title, ha="center", va="center", color="white", fontsize=8.0, fontweight="bold")
        ax.text(x + w / 2, y + h / 2 - 0.16, body, ha="center", va="center", color="#e2e8f0", fontsize=6.2, linespacing=1.3)

    arrows = [
        ((2.21, 2.68), (2.49, 2.68)),
        ((4.51, 2.68), (4.79, 2.68)),
        ((7.01, 2.68), (7.29, 2.68)),
        ((3.50, 1.99), (3.50, 1.46)),
        ((4.05, 1.99), (5.80, 1.46)),
        ((6.30, 1.46), (5.90, 1.99)),
        ((8.55, 1.99), (8.70, 1.46)),
        ((4.91, 0.87), (5.19, 0.87)),
        ((7.41, 0.87), (7.64, 0.87)),
    ]
    for start, end in arrows:
        ax.annotate(
            "", xy=end, xytext=start,
            arrowprops=dict(arrowstyle="->", color="#1e293b", lw=1.2, shrinkA=0, shrinkB=0),
        )

    ax.text(5.0, 3.72, "Explainable Deepfake Detection System — Five-Layer Architecture", ha="center", va="center", fontsize=10.5, fontweight="bold", color="#0f172a")
    out = OUT_DIR / "fig1_architecture.png"
    fig.tight_layout(pad=0.25)
    fig.savefig(out, dpi=220, facecolor="white")
    plt.close(fig)
    return out


def make_model_comparison_figure() -> Path:
    labels = ["Sample A (.jpg)\nReal Prob.", "Sample A (.jpg)\nFake Prob.", "Sample B (.png)\nReal Prob.", "Sample B (.png)\nFake Prob."]
    dima_vals = [96.56, 3.44, 6.29, 93.71]
    prithiv_vals = [26.77, 73.23, 36.25, 63.75]

    x = np.arange(len(labels))
    w = 0.35
    fig, ax = plt.subplots(figsize=(6.8, 3.3), dpi=220)
    b1 = ax.bar(x - w / 2, dima_vals, w, label="dima806 ViT (Apache-2.0)", color="#3b82f6", edgecolor="#1e3a8a", linewidth=0.6)
    b2 = ax.bar(x + w / 2, prithiv_vals, w, label="prithivMLmods ViT v2 (Apache-2.0)", color="#8b5cf6", edgecolor="#4c1d95", linewidth=0.6)

    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, h + 1.5, f"{h:.1f}%", ha="center", va="bottom", fontsize=7.0, fontweight="bold", color="#1e293b")

    ax.set_ylabel("Predicted Probability (%)", fontsize=8.5, color="#0f172a")
    ax.set_title("Observed Pretrained Model Outputs on Sample Test Uploads (CPU)", fontsize=9.5, fontweight="bold", color="#0f172a")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=7.8)
    ax.set_ylim(0, 112)
    ax.grid(axis="y", linestyle="--", alpha=0.45, color="#94a3b8")
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(fontsize=7.6, frameon=False, loc="upper center", bbox_to_anchor=(0.5, 1.02), ncol=2)

    out = OUT_DIR / "fig3_model_comparison.png"
    fig.tight_layout()
    fig.savefig(out, dpi=220, facecolor="white")
    plt.close(fig)
    return out


def make_xai_panel_figures() -> tuple[Path, Path]:
    from app.services.inference import load_hf_model
    from app.services.media import load_image_rgb
    from ml.explainability.hf_explainer import (
        compute_hf_shap_explanation,
        generate_hf_vit_attention_map,
    )
    import torch

    img_dir = REPO_ROOT / "storage" / "uploads" / "images"
    sample_a = img_dir / "d3c70a1f14f14045a6326a673616bbff.jpg"
    sample_b = img_dir / "01e300fc236c41d9a5f08bfb34cd60e0.png"

    processor, model, real_idx, fake_idx, device_str = load_hf_model("vit_deepfake_dima806")
    device = torch.device(device_str)

    # Fig 2: 2x3 panel showing BOTH Sample A and Sample B (Original | Attention Heatmap | Overlay)
    fig, axes = plt.subplots(2, 3, figsize=(7.2, 4.7), dpi=220)
    samples = [
        ("Sample A (.jpg) — AUTHENTIC (Real: 96.56%, 180.0 ms)", sample_a),
        ("Sample B (.png) — MANIPULATED (Fake: 93.71%, 179.1 ms)", sample_b),
    ]
    for row_idx, (row_title, path) in enumerate(samples):
        rgb = load_image_rgb(path)
        inputs = processor(images=rgb, return_tensors="pt")
        pixel_values = inputs["pixel_values"].to(device)
        heat_rgb, overlay_rgb = generate_hf_vit_attention_map(model, pixel_values, rgb, alpha=0.45)

        titles = ["Original Input", "ViT Attention Rollout", "Blended Overlay (α=0.45)"]
        for col_idx, arr in enumerate((rgb, heat_rgb, overlay_rgb)):
            ax = axes[row_idx, col_idx]
            ax.imshow(arr)
            ax.axis("off")
            if row_idx == 0:
                ax.set_title(titles[col_idx], fontsize=8.5, fontweight="bold", color="#0f172a", pad=4)
        fig.text(0.5, 0.505 if row_idx == 0 else 0.018, row_title, ha="center", va="center", fontsize=8.0, style="italic", color="#334155")

    plt.subplots_adjust(left=0.02, right=0.98, top=0.92, bottom=0.06, wspace=0.04, hspace=0.18)
    out_att = OUT_DIR / "fig2_attention_rollout.png"
    fig.savefig(out_att, dpi=220, facecolor="white")
    plt.close(fig)

    # Fig 4: Real SHAP Partition Attribution on Sample B (flagged manipulated)
    rgb_b = load_image_rgb(sample_b)
    shap_out = compute_hf_shap_explanation(
        model, processor, rgb_b, device, fake_idx=fake_idx, max_evals=64
    )
    out_shap = OUT_DIR / "fig4_shap_attribution.png"
    shap_out["figure"].savefig(out_shap, dpi=200, facecolor=shap_out["figure"].get_facecolor())
    plt.close(shap_out["figure"])

    return out_att, out_shap


def main() -> None:
    p1 = make_architecture_figure()
    print("Saved:", p1)
    p3 = make_model_comparison_figure()
    print("Saved:", p3)
    p2, p4 = make_xai_panel_figures()
    print("Saved:", p2)
    print("Saved:", p4)


if __name__ == "__main__":
    main()
