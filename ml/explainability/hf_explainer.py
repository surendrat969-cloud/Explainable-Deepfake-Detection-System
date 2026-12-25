"""HuggingFace ViT Attention Rollout + Gradient-weighted attention explanations."""

from __future__ import annotations

import cv2
import numpy as np
import torch


def generate_hf_vit_attention_map(
    model,
    pixel_values: torch.Tensor,
    original_rgb: np.ndarray,
    *,
    alpha: float = 0.45,
) -> tuple[np.ndarray, np.ndarray]:
    """Compute genuine Attention Rollout across all ViT encoder layers."""
    model.eval()
    with torch.no_grad():
        outputs = model(pixel_values=pixel_values, output_attentions=True)
    attentions = getattr(outputs, "attentions", None)
    if not attentions:
        raise RuntimeError("Transformer model did not return attention weights.")

    # Fuse heads and multiply with residual connection (Abnar & Zuidema, 2020)
    num_tokens = attentions[0].size(-1)
    result = torch.eye(num_tokens, device=attentions[0].device)
    for attn in attentions:
        heads_fused = attn[0].mean(dim=0)
        eye = torch.eye(num_tokens, device=heads_fused.device)
        attn_res = heads_fused + eye
        attn_norm = attn_res / attn_res.sum(dim=-1, keepdim=True).clamp(min=1e-8)
        result = attn_norm @ result

    # Exclude CLS token (index 0)
    cls_attn = result[0, 1:].detach().cpu().numpy()
    grid_size = int(np.sqrt(cls_attn.size))
    if grid_size * grid_size != cls_attn.size:
        cls_attn = cls_attn[: grid_size * grid_size]
    mask = cls_attn.reshape(grid_size, grid_size).astype(np.float32)

    m_min, m_max = float(mask.min()), float(mask.max())
    if m_max - m_min > 1e-8:
        mask = (mask - m_min) / (m_max - m_min)
    else:
        mask = np.zeros_like(mask, dtype=np.float32)

    h, w = original_rgb.shape[:2]
    mask_resized = cv2.resize(mask, (w, h), interpolation=cv2.INTER_CUBIC)
    mask_resized = np.clip(mask_resized, 0.0, 1.0)
    heat_bgr = cv2.applyColorMap(np.uint8(255 * mask_resized), cv2.COLORMAP_JET)
    heat_rgb = cv2.cvtColor(heat_bgr, cv2.COLOR_BGR2RGB)
    overlay_rgb = np.uint8(
        np.clip(original_rgb.astype(np.float32) * (1.0 - alpha) + heat_rgb * alpha, 0, 255)
    )
    return heat_rgb, overlay_rgb


def compute_hf_shap_explanation(
    model,
    processor,
    image_rgb: np.ndarray,
    device: torch.device,
    *,
    fake_idx: int = 1,
    max_evals: int = 90,
):
    """Compute genuine SHAP Partition attributions for a HuggingFace image classifier."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import shap

    model.eval()
    work_rgb = cv2.resize(image_rgb, (112, 112), interpolation=cv2.INTER_AREA)

    def predict_batch(imgs: np.ndarray) -> np.ndarray:
        pil_list = [np.clip(img, 0, 255).astype(np.uint8) for img in imgs]
        inputs = processor(images=pil_list, return_tensors="pt")
        pixel_values = inputs["pixel_values"].to(device)
        with torch.no_grad():
            probs = torch.softmax(model(pixel_values=pixel_values).logits, dim=-1).cpu().numpy()
        return probs

    masker = shap.maskers.Image("blur(16,16)", work_rgb.shape)
    explainer = shap.Explainer(predict_batch, masker, output_names=["real", "fake"])
    shap_values = explainer(
        work_rgb[np.newaxis, ...],
        max_evals=max_evals,
        batch_size=16,
        outputs=[fake_idx],
    )

    vals = shap_values.values[0, :, :, :, 0]
    signed_map = vals.sum(axis=-1)
    base_val = float(np.atleast_1d(shap_values.base_values[0])[0])

    grid_n = 4
    ch = max(signed_map.shape[0] // grid_n, 1)
    cw = max(signed_map.shape[1] // grid_n, 1)
    contributions = []
    for r in range(grid_n):
        for c in range(grid_n):
            patch = signed_map[r * ch : (r + 1) * ch, c * cw : (c + 1) * cw]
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

    fig, axes = plt.subplots(1, 2, figsize=(9, 4), facecolor="#0b1124")
    axes[0].imshow(work_rgb)
    axes[0].set_title("Analyzed Image (SHAP Grid)", color="#e2e8f0", fontsize=10)
    axes[0].axis("off")

    vmax = max(float(np.abs(signed_map).max()), 1e-6)
    im = axes[1].imshow(signed_map, cmap="coolwarm", vmin=-vmax, vmax=vmax)
    axes[1].set_title("SHAP Contribution → FAKE", color="#e2e8f0", fontsize=10)
    axes[1].axis("off")
    cbar = fig.colorbar(im, ax=axes[1], fraction=0.046, pad=0.04)
    cbar.ax.tick_params(colors="#cbd5e1", labelsize=8)
    fig.tight_layout()

    return {
        "method": "shap_partition",
        "base_value": round(base_val, 6),
        "region_contributions": contributions,
        "figure": fig,
    }
