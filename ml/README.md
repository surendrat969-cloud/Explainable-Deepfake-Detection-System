# ML Research & Model Pipeline

This directory holds standalone PyTorch architectures, training/evaluation scripts, dataset documentation, and Explainable AI modules (Grad-CAM, SHAP, ViT Attention).

## Planned Models (Phase 6)
1. **Baseline CNN (`cnn_baseline`)** — Lightweight convolutional network for fast baseline comparison.
2. **EfficientNet-B0 (`efficientnet_b0`)** — Primary transfer-learning model tuned for 4 GB VRAM (RTX 2050) with mixed precision (`amp`).
3. **Vision Transformer (`vit_tiny` / `vit_b16`)** — Comparative experiment with attention-map visualization.

## Hardware Target
- Detected development GPU: NVIDIA GeForce RTX 2050 (4 GB VRAM)
- Recommended training settings: `batch_size: 16`, `image_size: 224`, `fp16: true`, gradient accumulation if needed.
- Full CPU fallback supported when CUDA is unavailable.

## Integrity Policy
Trained checkpoints are stored in `ml/weights/` (gitignored). The backend inspects checkpoints and metadata JSON before marking any model as `trained`. No placeholder weights or fabricated metrics are ever reported.
