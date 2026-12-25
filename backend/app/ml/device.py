"""Honest hardware/device detection and checkpoint discovery."""

from __future__ import annotations

from pathlib import Path

from app.schemas.health import ComputeDeviceInfo


def detect_compute_device(allow_gpu: bool = True) -> ComputeDeviceInfo:
    """Detect whether PyTorch and CUDA are actually available in this runtime."""
    try:
        import torch  # type: ignore[import-not-found]
    except ImportError:
        return ComputeDeviceInfo(
            pytorch_installed=False,
            cuda_available=False,
            active_device="cpu",
            device_name=None,
            note="PyTorch is not installed in the current environment yet (planned for Phase 5-6).",
        )

    cuda_available = bool(allow_gpu and torch.cuda.is_available())
    if cuda_available:
        try:
            device_name = torch.cuda.get_device_name(0)
        except Exception:
            device_name = "CUDA Device 0"
        return ComputeDeviceInfo(
            pytorch_installed=True,
            cuda_available=True,
            active_device="cuda:0",
            device_name=device_name,
            note="CUDA GPU acceleration is available and enabled.",
        )

    return ComputeDeviceInfo(
        pytorch_installed=True,
        cuda_available=False,
        active_device="cpu",
        device_name=None,
        note="Running on CPU (CUDA unavailable or disabled via ALLOW_GPU=false).",
    )


def discover_trained_weights(weights_dir: Path) -> list[str]:
    """List actual model checkpoint files or pretrained directories present in weights_dir."""
    if not weights_dir.is_dir():
        return []
    supported_suffixes = {".pt", ".pth", ".onnx", ".ckpt"}
    found: list[str] = []
    for entry in weights_dir.iterdir():
        if entry.is_file() and entry.suffix.lower() in supported_suffixes:
            found.append(entry.name)
        elif entry.is_dir() and (entry / "config.json").is_file():
            found.append(entry.name)
    return sorted(found)
