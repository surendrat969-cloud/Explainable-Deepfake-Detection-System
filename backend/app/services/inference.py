"""Real PyTorch & HuggingFace Transformers inference + Explainable AI service.

Never fabricates predictions or confidence scores.
"""

from __future__ import annotations

import logging
import sys
import time
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from app.core.config import get_settings
from app.services.media import load_image_rgb, save_rgb_image

logger = logging.getLogger(__name__)

_REPO_ROOT = Path(__file__).resolve().parents[3]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

EXPLANATION_CAVEAT = (
    "Highlighted regions represent model attention or local feature contribution toward the "
    "model's prediction. They are NOT independently verified forensic proof of manipulation."
)

WEIGHT_FILENAMES = {
    "efficientnet_b0": "efficientnet_b0_deepfake.pt",
    "cnn_baseline": "cnn_baseline_deepfake.pt",
    "vit_experiment": "vit_experiment_deepfake.pt",
}

HF_MODEL_DIRS = {
    "vit_deepfake_dima806": "hf_vit_dima806",
    "vit_deepfake_v2_prithiv": "hf_deepfake_detector",
}


class ModelNotTrainedError(RuntimeError):
    """Raised honestly when no trained PyTorch checkpoint or HF model directory exists."""


@dataclass
class PredictionOutput:
    model_name: str
    model_version: str
    prediction_label: str  # "real" | "fake"
    verdict_text: str
    confidence_score: float
    fake_probability: float
    real_probability: float
    inference_device: str
    inference_time_ms: float
    gradcam_data: dict[str, Any] | None = None
    shap_data: dict[str, Any] | None = None


_MODEL_CACHE: dict[str, tuple[Any, ...]] = {}


def resolve_checkpoint_path(model_name: str) -> Path:
    settings = get_settings()
    if model_name in HF_MODEL_DIRS:
        return settings.ml_weights_path / HF_MODEL_DIRS[model_name]
    filename = WEIGHT_FILENAMES.get(model_name, f"{model_name}_deepfake.pt")
    return settings.ml_weights_path / filename


def is_model_trained(model_name: str) -> bool:
    path = resolve_checkpoint_path(model_name)
    if model_name in HF_MODEL_DIRS:
        return path.is_dir() and (path / "config.json").is_file()
    return path.is_file()


def _preprocess_rgb(rgb: np.ndarray, image_size: int = 224):
    from torchvision import transforms

    tf = transforms.Compose(
        [
            transforms.ToPILImage(),
            transforms.Resize((image_size, image_size)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
        ]
    )
    return tf(rgb)


def _infer_label_indices(id2label: dict[int, str]) -> tuple[int, int]:
    """Identify real vs. fake class indices from HuggingFace id2label metadata."""
    real_idx, fake_idx = 0, 1
    for raw_k, raw_v in id2label.items():
        k = int(raw_k)
        label = str(raw_v).lower()
        if any(tok in label for tok in ("fake", "deepfake", "spoof", "ai", "synthetic", "manip")):
            fake_idx = k
        elif any(tok in label for tok in ("real", "realism", "authentic", "human", "genuine")):
            real_idx = k
    return real_idx, fake_idx


def load_hf_model(model_name: str):
    """Load a locally saved HuggingFace ViT deepfake detector (offline, cached)."""
    model_dir = resolve_checkpoint_path(model_name)
    if not (model_dir.is_dir() and (model_dir / "config.json").is_file()):
        raise ModelNotTrainedError(
            f"Pretrained model '{model_name}' not found at '{model_dir}'. "
            "No predictions were fabricated."
        )

    import torch
    from transformers import AutoImageProcessor, AutoModelForImageClassification

    cache_key = f"hf::{model_name}"
    if cache_key in _MODEL_CACHE:
        return _MODEL_CACHE[cache_key]

    settings = get_settings()
    device_str = "cuda:0" if (settings.allow_gpu and torch.cuda.is_available()) else "cpu"
    device = torch.device(device_str)

    processor = AutoImageProcessor.from_pretrained(str(model_dir), local_files_only=True)
    model = AutoModelForImageClassification.from_pretrained(
        str(model_dir),
        local_files_only=True,
        attn_implementation="eager",
    )
    model.to(device)
    model.eval()
    real_idx, fake_idx = _infer_label_indices(model.config.id2label)

    _MODEL_CACHE[cache_key] = (processor, model, real_idx, fake_idx, device_str)
    return _MODEL_CACHE[cache_key]


def load_trained_model(model_name: str):
    """Load a trained custom PyTorch checkpoint from ml/weights/, caching in memory."""
    ckpt_path = resolve_checkpoint_path(model_name)
    if not ckpt_path.is_file():
        raise ModelNotTrainedError(
            f"Model '{model_name}' has not been trained yet (missing checkpoint "
            f"'{ckpt_path.name}' in ml/weights/). Train it with "
            f"`python ml/training/train.py --model {model_name}` before running inference. "
            "This system never fabricates predictions or confidence scores."
        )

    import torch
    from ml.models.architectures import build_model

    if model_name in _MODEL_CACHE:
        return _MODEL_CACHE[model_name]

    settings = get_settings()
    device_str = "cuda:0" if (settings.allow_gpu and torch.cuda.is_available()) else "cpu"
    device = torch.device(device_str)

    checkpoint = torch.load(ckpt_path, map_location=device, weights_only=False)
    model = build_model(model_name, num_classes=2, pretrained=False)
    state_dict = checkpoint.get("state_dict", checkpoint)
    model.load_state_dict(state_dict)
    model.to(device)
    model.eval()

    class_to_idx = checkpoint.get("class_to_idx", {"real": 0, "fake": 1})
    image_size = int(checkpoint.get("image_size", 224))
    _MODEL_CACHE[model_name] = (model, class_to_idx, image_size, device_str)
    return _MODEL_CACHE[model_name]


def clear_model_cache() -> None:
    _MODEL_CACHE.clear()


def _run_hf_inference(
    image_path: Path,
    model_name: str,
    model_version: str,
    *,
    generate_gradcam: bool,
    generate_shap: bool,
) -> PredictionOutput:
    import torch

    processor, model, real_idx, fake_idx, device_str = load_hf_model(model_name)
    device = torch.device(device_str)

    rgb = load_image_rgb(image_path)
    inputs = processor(images=rgb, return_tensors="pt")
    pixel_values = inputs["pixel_values"].to(device)

    start = time.perf_counter()
    with torch.no_grad():
        logits = model(pixel_values=pixel_values).logits
        probs = torch.softmax(logits, dim=-1)[0].detach().cpu().numpy()
    elapsed_ms = round((time.perf_counter() - start) * 1000.0, 2)

    fake_prob = float(probs[fake_idx])
    real_prob = float(probs[real_idx])
    if fake_prob >= real_prob:
        label = "fake"
        verdict = "POTENTIALLY MANIPULATED IMAGE"
        confidence = round(fake_prob, 4)
    else:
        label = "real"
        verdict = "AUTHENTIC IMAGE"
        confidence = round(real_prob, 4)

    settings = get_settings()
    heatmap_dir = settings.storage_path / "heatmaps"
    heatmap_dir.mkdir(parents=True, exist_ok=True)

    gradcam_data = None
    if generate_gradcam:
        try:
            from ml.explainability.hf_explainer import generate_hf_vit_attention_map

            heat_rgb, overlay_rgb = generate_hf_vit_attention_map(model, pixel_values, rgb)
            uid = uuid.uuid4().hex
            heat_file = f"vit_attention_{uid}_heat.png"
            overlay_file = f"vit_attention_{uid}_overlay.png"
            save_rgb_image(heat_rgb, heatmap_dir / heat_file)
            save_rgb_image(overlay_rgb, heatmap_dir / overlay_file)
            gradcam_data = {
                "method": "vit_attention",
                "target_layer": f"{model.config.model_type}.encoder.layer[*].attention",
                "heatmap_filename": heat_file,
                "overlay_filename": overlay_file,
                "caveat_note": EXPLANATION_CAVEAT,
            }
        except Exception as exc:
            logger.warning("ViT attention rollout failed: %s", type(exc).__name__)

    shap_data = None
    if generate_shap:
        try:
            import matplotlib.pyplot as plt
            from ml.explainability.hf_explainer import compute_hf_shap_explanation

            shap_out = compute_hf_shap_explanation(
                model, processor, rgb, device, fake_idx=fake_idx
            )
            plot_file = f"shap_{uuid.uuid4().hex}.png"
            shap_out["figure"].savefig(
                heatmap_dir / plot_file, dpi=120, facecolor=shap_out["figure"].get_facecolor()
            )
            plt.close(shap_out["figure"])
            shap_data = {
                "method": shap_out["method"],
                "plot_filename": plot_file,
                "feature_contributions_json": shap_out["region_contributions"],
                "base_value": shap_out["base_value"],
                "caveat_note": EXPLANATION_CAVEAT,
            }
        except Exception as exc:
            logger.warning("SHAP explanation failed for HF model: %s", type(exc).__name__)

    return PredictionOutput(
        model_name=model_name,
        model_version=model_version,
        prediction_label=label,
        verdict_text=verdict,
        confidence_score=confidence,
        fake_probability=round(fake_prob, 4),
        real_probability=round(real_prob, 4),
        inference_device=device_str,
        inference_time_ms=elapsed_ms,
        gradcam_data=gradcam_data,
        shap_data=shap_data,
    )


def run_image_inference(
    image_path: Path,
    model_name: str,
    model_version: str = "1.0.0",
    *,
    generate_gradcam: bool = True,
    generate_shap: bool = False,
) -> PredictionOutput:
    """Execute genuine PyTorch or HuggingFace ViT inference + optional XAI."""
    if model_name in HF_MODEL_DIRS:
        return _run_hf_inference(
            image_path,
            model_name,
            model_version,
            generate_gradcam=generate_gradcam,
            generate_shap=generate_shap,
        )

    import torch

    model, class_to_idx, image_size, device_str = load_trained_model(model_name)
    device = torch.device(device_str)

    rgb = load_image_rgb(image_path)
    tensor = _preprocess_rgb(rgb, image_size=image_size).unsqueeze(0).to(device)

    fake_idx = int(class_to_idx.get("fake", 1))
    real_idx = int(class_to_idx.get("real", 0))

    start = time.perf_counter()
    with torch.no_grad():
        logits = model(tensor)
        probs = torch.softmax(logits, dim=1)[0].cpu().numpy()
    elapsed_ms = round((time.perf_counter() - start) * 1000.0, 2)

    fake_prob = float(probs[fake_idx])
    real_prob = float(probs[real_idx])
    if fake_prob >= real_prob:
        label = "fake"
        verdict = "POTENTIALLY MANIPULATED IMAGE"
        confidence = round(fake_prob, 4)
        target_class = fake_idx
    else:
        label = "real"
        verdict = "AUTHENTIC IMAGE"
        confidence = round(real_prob, 4)
        target_class = real_idx

    settings = get_settings()
    heatmap_dir = settings.storage_path / "heatmaps"
    heatmap_dir.mkdir(parents=True, exist_ok=True)

    gradcam_data = None
    if generate_gradcam:
        try:
            if model_name == "vit_experiment":
                from ml.explainability.attention import generate_vit_attention_rollout

                heat_rgb, overlay_rgb = generate_vit_attention_rollout(model, tensor, rgb)
                layer_name = "vit.blocks[*].attn"
                method = "vit_attention"
            else:
                from ml.explainability.gradcam import GradCAM
                from ml.models.architectures import get_gradcam_target_layer

                layer_name, layer_module = get_gradcam_target_layer(model)
                cam = GradCAM(model, layer_module, layer_name)
                result = cam.generate(tensor, rgb, target_class=target_class)
                heat_rgb = result.heatmap_rgb
                overlay_rgb = result.overlay_rgb
                method = "gradcam"

            uid = uuid.uuid4().hex
            heat_file = f"{method}_{uid}_heat.png"
            overlay_file = f"{method}_{uid}_overlay.png"
            save_rgb_image(heat_rgb, heatmap_dir / heat_file)
            save_rgb_image(overlay_rgb, heatmap_dir / overlay_file)
            gradcam_data = {
                "method": method,
                "target_layer": layer_name,
                "heatmap_filename": heat_file,
                "overlay_filename": overlay_file,
                "caveat_note": EXPLANATION_CAVEAT,
            }
        except Exception as exc:
            logger.warning("Explanation generation failed: %s", type(exc).__name__)

    shap_data = None
    if generate_shap:
        try:
            import matplotlib.pyplot as plt
            from ml.explainability.shap_explainer import compute_shap_explanation

            shap_out = compute_shap_explanation(
                model,
                rgb,
                device,
                lambda arr: _preprocess_rgb(arr, image_size=image_size),
                target_class=fake_idx,
                class_name="fake",
            )
            plot_file = f"shap_{uuid.uuid4().hex}.png"
            shap_out.figure.savefig(
                heatmap_dir / plot_file, dpi=120, facecolor=shap_out.figure.get_facecolor()
            )
            plt.close(shap_out.figure)
            shap_data = {
                "method": shap_out.method,
                "plot_filename": plot_file,
                "feature_contributions_json": shap_out.region_contributions,
                "base_value": shap_out.base_value,
                "caveat_note": EXPLANATION_CAVEAT,
            }
        except Exception as exc:
            logger.warning("SHAP generation failed: %s", type(exc).__name__)

    return PredictionOutput(
        model_name=model_name,
        model_version=model_version,
        prediction_label=label,
        verdict_text=verdict,
        confidence_score=confidence,
        fake_probability=round(fake_prob, 4),
        real_probability=round(real_prob, 4),
        inference_device=device_str,
        inference_time_ms=elapsed_ms,
        gradcam_data=gradcam_data,
        shap_data=shap_data,
    )
