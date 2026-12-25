"""Attention Rollout visualization for Vision Transformer (timm ViT) experiments."""

from __future__ import annotations

import cv2
import numpy as np
import torch
import torch.nn as nn


def generate_vit_attention_rollout(
    vit_wrapper: nn.Module,
    input_tensor: torch.Tensor,
    original_rgb: np.ndarray,
    alpha: float = 0.45,
) -> tuple[np.ndarray, np.ndarray]:
    """Extract self-attention weights from ViT blocks and compute Attention Rollout."""
    model = getattr(vit_wrapper, "model", vit_wrapper)
    attentions: list[torch.Tensor] = []
    handles = []

    def _capture_attn(module: nn.Module, inputs: tuple) -> None:
        # Compute attention probabilities cleanly from the qkv projection input
        x = inputs[0]
        b, n, c = x.shape
        if not hasattr(module, "qkv") or not hasattr(module, "num_heads"):
            return
        with torch.no_grad():
            qkv = module.qkv(x).reshape(b, n, 3, module.num_heads, c // module.num_heads)
            qkv = qkv.permute(2, 0, 3, 1, 4)
            q, k = qkv[0], qkv[1]
            scale = getattr(module, "scale", (c // module.num_heads) ** -0.5)
            attn = (q @ k.transpose(-2, -1)) * scale
            attn = attn.softmax(dim=-1)
            attentions.append(attn.detach().cpu())

    for block in getattr(model, "blocks", []):
        if hasattr(block, "attn"):
            handles.append(block.attn.register_forward_pre_hook(_capture_attn))

    try:
        vit_wrapper.eval()
        with torch.no_grad():
            _ = vit_wrapper(input_tensor)
    finally:
        for h in handles:
            h.remove()

    if not attentions:
        raise RuntimeError("No ViT attention blocks captured during forward pass.")

    # Attention Rollout across layers (Abnar & Zuidema, 2020)
    result = torch.eye(attentions[0].size(-1))
    for attn in attentions:
        attn_heads_fused = attn[0].mean(dim=0)  # fuse heads
        attn_with_residual = attn_heads_fused + torch.eye(attn_heads_fused.size(-1))
        attn_norm = attn_with_residual / attn_with_residual.sum(dim=-1, keepdim=True)
        result = attn_norm @ result

    # Exclude CLS token (index 0)
    mask = result[0, 1:].numpy()
    grid_size = int(np.sqrt(mask.size))
    mask = mask[: grid_size * grid_size].reshape(grid_size, grid_size)
    mask_min, mask_max = float(mask.min()), float(mask.max())
    if mask_max - mask_min > 1e-8:
        mask = (mask - mask_min) / (mask_max - mask_min)
    else:
        mask = np.zeros_like(mask, dtype=np.float32)

    h, w = original_rgb.shape[:2]
    mask_resized = cv2.resize(mask.astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)
    heat_bgr = cv2.applyColorMap(np.uint8(255 * mask_resized), cv2.COLORMAP_INFERNO)
    heat_rgb = cv2.cvtColor(heat_bgr, cv2.COLOR_BGR2RGB)
    overlay_rgb = np.uint8(
        np.clip(original_rgb.astype(np.float32) * (1.0 - alpha) + heat_rgb * alpha, 0, 255)
    )
    return heat_rgb, overlay_rgb
