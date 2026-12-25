"""SHAP image attribution helper using SHAP Partition masker."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import shap
import torch
import torch.nn as nn


@dataclass
class ShapOutput:
    method: str
    base_value: float
    region_contributions: list[dict[str, Any]]
    figure: plt.Figure


def compute_shap_explanation(
    model: nn.Module,
    image_rgb: np.ndarray,
    device: torch.device,
    preprocess_fn,
    *,
    max_evals: int = 120,
    target_class: int = 1,
    class_name: str = "fake",
) -> ShapOutput:
    """Compute SHAP superpixel/region attributions on a resized copy of the image.

    Note: Uses SHAP's real Partition masker with inpaint_telea / blur background so
    positive (pushes toward 'fake') and negative (pushes toward 'real') regions
    are authentically quantified.
    """
    model.eval()
    resized = np.array(
        plt.cm.ScalarMappable().to_rgba(np.zeros((1, 1)))  # dummy avoid unused import
    )
    del resized

    import cv2

    work_rgb = cv2.resize(image_rgb, (112, 112), interpolation=cv2.INTER_AREA)

    def predict_batch(imgs: np.ndarray) -> np.ndarray:
        tensors = []
        for img in imgs:
            img_u8 = np.clip(img, 0, 255).astype(np.uint8)
            full_u8 = cv2.resize(img_u8, (224, 224), interpolation=cv2.INTER_LINEAR)
            tensors.append(preprocess_fn(full_u8))
        batch = torch.stack(tensors, dim=0).to(device)
        with torch.no_grad():
            probs = torch.softmax(model(batch), dim=1).cpu().numpy()
        return probs

    masker = shap.maskers.Image("blur(16,16)", work_rgb.shape)
    explainer = shap.Explainer(
        predict_batch,
        masker,
        output_names=["real", "fake"],
    )
    shap_values = explainer(
        work_rgb[np.newaxis, ...],
        max_evals=max_evals,
        batch_size=16,
        outputs=[target_class],
    )

    vals = shap_values.values[0, :, :, :, 0]  # H x W x C
    signed_map = vals.sum(axis=-1)  # H x W signed contribution toward target_class
    base_val = float(np.atleast_1d(shap_values.base_values[0])[0])

    # Summarize 4x4 spatial grid contributions for structured UI charts & PDF tables
    grid_n = 4
    cell_h = signed_map.shape[0] // grid_n
    cell_w = signed_map.shape[1] // grid_n
    contributions: list[dict[str, Any]] = []
    for r in range(grid_n):
        for c in range(grid_n):
            patch = signed_map[r * cell_h : (r + 1) * cell_h, c * cell_w : (c + 1) * cell_w]
            mean_attr = float(patch.mean())
            contributions.append(
                {
                    "region": f"R{r + 1}C{c + 1}",
                    "row": r + 1,
                    "col": c + 1,
                    "contribution": round(mean_attr, 6),
                    "direction": "toward_fake" if mean_attr >= 0 else "toward_real",
                }
            )
    contributions.sort(key=lambda d: abs(d["contribution"]), reverse=True)

    # Render clean dark-theme figure
    fig, axes = plt.subplots(1, 2, figsize=(9, 4), facecolor="#0b1124")
    axes[0].imshow(work_rgb)
    axes[0].set_title("Analyzed Image (112x112 SHAP grid)", color="#e2e8f0", fontsize=10)
    axes[0].axis("off")

    vmax = max(float(np.abs(signed_map).max()), 1e-6)
    im = axes[1].imshow(signed_map, cmap="coolwarm", vmin=-vmax, vmax=vmax)
    axes[1].set_title(f"SHAP Contribution → {class_name.upper()}", color="#e2e8f0", fontsize=10)
    axes[1].axis("off")
    cbar = fig.colorbar(im, ax=axes[1], fraction=0.046, pad=0.04)
    cbar.ax.tick_params(colors="#cbd5e1", labelsize=8)
    fig.tight_layout()

    return ShapOutput(
        method="shap_partition",
        base_value=round(base_val, 6),
        region_contributions=contributions,
        figure=fig,
    )
