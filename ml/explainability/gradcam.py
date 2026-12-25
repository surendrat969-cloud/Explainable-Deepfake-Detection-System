"""Genuine Grad-CAM implementation using PyTorch forward/backward hooks."""

from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F


@dataclass
class GradCamOutput:
    heatmap_rgb: np.ndarray  # HxWx3 uint8 pure heatmap
    overlay_rgb: np.ndarray  # HxWx3 uint8 blended over original image
    target_layer_name: str
    target_class: int


class GradCAM:
    """Compute class-discriminative localization maps via Grad-CAM."""

    def __init__(self, model: nn.Module, target_layer: nn.Module, layer_name: str) -> None:
        self.model = model
        self.target_layer = target_layer
        self.layer_name = layer_name
        self._activations: torch.Tensor | None = None
        self._gradients: torch.Tensor | None = None
        self._handles: list[torch.utils.hooks.RemovableHandle] = []

    def _register_hooks(self) -> None:
        def fwd_hook(_module: nn.Module, _inputs: tuple, output: torch.Tensor) -> None:
            self._activations = output.detach()

        def bwd_hook(_module: nn.Module, _grad_in: tuple, grad_out: tuple[torch.Tensor]) -> None:
            self._gradients = grad_out[0].detach()

        self._handles.append(self.target_layer.register_forward_hook(fwd_hook))
        self._handles.append(self.target_layer.register_full_backward_hook(bwd_hook))

    def remove_hooks(self) -> None:
        for handle in self._handles:
            handle.remove()
        self._handles.clear()

    def generate(
        self,
        input_tensor: torch.Tensor,
        original_rgb: np.ndarray,
        target_class: int | None = None,
        alpha: float = 0.45,
    ) -> GradCamOutput:
        """Run forward/backward pass and return heatmap + overlay RGB arrays."""
        self.model.eval()
        self._register_hooks()
        try:
            tensor = input_tensor.clone().detach().requires_grad_(True)
            self.model.zero_grad(set_to_none=True)
            logits = self.model(tensor)

            if target_class is None:
                target_class = int(torch.argmax(logits, dim=1).item())

            score = logits[:, target_class].sum()
            score.backward()

            if self._activations is None or self._gradients is None:
                raise RuntimeError("Grad-CAM hooks did not capture activations or gradients.")

            weights = self._gradients.mean(dim=(2, 3), keepdim=True)
            cam = (weights * self._activations).sum(dim=1, keepdim=True)
            cam = F.relu(cam)
            cam = cam.squeeze().cpu().numpy()

            if cam.ndim == 0:
                cam = np.zeros((1, 1), dtype=np.float32)

            cam_min, cam_max = float(cam.min()), float(cam.max())
            if cam_max - cam_min > 1e-8:
                cam = (cam - cam_min) / (cam_max - cam_min)
            else:
                cam = np.zeros_like(cam, dtype=np.float32)

            h, w = original_rgb.shape[:2]
            cam_resized = cv2.resize(cam.astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)
            heatmap_uint8 = np.uint8(255 * cam_resized)
            heatmap_bgr = cv2.applyColorMap(heatmap_uint8, cv2.COLORMAP_JET)
            heatmap_rgb = cv2.cvtColor(heatmap_bgr, cv2.COLOR_BGR2RGB)

            overlay_rgb = np.uint8(
                np.clip(original_rgb.astype(np.float32) * (1.0 - alpha) + heatmap_rgb * alpha, 0, 255)
            )
            return GradCamOutput(
                heatmap_rgb=heatmap_rgb,
                overlay_rgb=overlay_rgb,
                target_layer_name=self.layer_name,
                target_class=target_class,
            )
        finally:
            self.remove_hooks()
