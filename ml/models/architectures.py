"""Real PyTorch deepfake classification architectures: CNN, EfficientNet-B0, and ViT."""

from __future__ import annotations

import torch
import torch.nn as nn
from torchvision import models


class BaselineDeepfakeCNN(nn.Module):
    """Lightweight 4-block CNN baseline for binary real/fake classification."""

    def __init__(self, num_classes: int = 2, dropout: float = 0.3) -> None:
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(3, 32, kernel_size=3, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2),
            nn.Conv2d(32, 64, kernel_size=3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2),
            nn.Conv2d(64, 128, kernel_size=3, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2),
            nn.Conv2d(128, 256, kernel_size=3, padding=1),
            nn.BatchNorm2d(256),
            nn.ReLU(inplace=True),
            nn.AdaptiveAvgPool2d((1, 1)),
        )
        self.classifier = nn.Sequential(
            nn.Flatten(),
            nn.Dropout(p=dropout),
            nn.Linear(256, 128),
            nn.ReLU(inplace=True),
            nn.Dropout(p=dropout * 0.5),
            nn.Linear(128, num_classes),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.classifier(self.features(x))

    def gradcam_target_layer(self) -> nn.Module:
        """Last convolutional layer for Grad-CAM."""
        return self.features[12]


class EfficientNetB0Deepfake(nn.Module):
    """Transfer-learning EfficientNet-B0 classifier tuned for 4 GB VRAM GPUs."""

    def __init__(
        self,
        num_classes: int = 2,
        pretrained: bool = False,
        dropout: float = 0.3,
    ) -> None:
        super().__init__()
        weights = models.EfficientNet_B0_Weights.DEFAULT if pretrained else None
        self.backbone = models.efficientnet_b0(weights=weights)
        in_features = self.backbone.classifier[1].in_features
        self.backbone.classifier = nn.Sequential(
            nn.Dropout(p=dropout, inplace=True),
            nn.Linear(in_features, num_classes),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.backbone(x)

    def gradcam_target_layer(self) -> nn.Module:
        """Last convolutional feature block for Grad-CAM."""
        return self.backbone.features[-1]


class ViTDeepfakeExperiment(nn.Module):
    """Vision Transformer comparative experiment using timm."""

    def __init__(
        self,
        model_name: str = "vit_small_patch16_224",
        num_classes: int = 2,
        pretrained: bool = False,
    ) -> None:
        super().__init__()
        import timm

        self.model_name = model_name
        self.model = timm.create_model(
            model_name,
            pretrained=pretrained,
            num_classes=num_classes,
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.model(x)


def build_model(
    architecture_name: str,
    *,
    num_classes: int = 2,
    pretrained: bool = False,
    dropout: float = 0.3,
) -> nn.Module:
    """Factory returning the requested PyTorch model architecture."""
    key = architecture_name.strip().lower()
    if key == "cnn_baseline":
        return BaselineDeepfakeCNN(num_classes=num_classes, dropout=dropout)
    if key == "efficientnet_b0":
        return EfficientNetB0Deepfake(
            num_classes=num_classes, pretrained=pretrained, dropout=dropout
        )
    if key == "vit_experiment":
        return ViTDeepfakeExperiment(num_classes=num_classes, pretrained=pretrained)
    raise ValueError(
        f"Unknown model architecture '{architecture_name}'. "
        "Supported: cnn_baseline, efficientnet_b0, vit_experiment."
    )


def get_gradcam_target_layer(model: nn.Module) -> tuple[str, nn.Module]:
    """Return human-readable layer name and nn.Module for Grad-CAM hooks."""
    if isinstance(model, EfficientNetB0Deepfake):
        return "backbone.features[-1]", model.gradcam_target_layer()
    if isinstance(model, BaselineDeepfakeCNN):
        return "features[12]", model.gradcam_target_layer()
    raise ValueError("Grad-CAM is only supported on convolutional models (CNN / EfficientNet-B0).")
