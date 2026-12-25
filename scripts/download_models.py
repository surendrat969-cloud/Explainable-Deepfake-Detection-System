"""Idempotent downloader for Apache-2.0 pretrained Vision Transformer models."""

from __future__ import annotations

import os
from pathlib import Path

MODELS = (
    ("dima806/deepfake_vs_real_image_detection", "hf_vit_dima806"),
    ("prithivMLmods/Deep-Fake-Detector-v2-Model", "hf_deepfake_detector"),
)


def main() -> None:
    weights_root = Path(os.getenv("ML_WEIGHTS_DIR", "ml/weights")).resolve()
    weights_root.mkdir(parents=True, exist_ok=True)

    missing = [
        (repo_id, weights_root / folder)
        for repo_id, folder in MODELS
        if not (weights_root / folder / "config.json").is_file()
    ]
    if not missing:
        print("All pretrained models are already present in", weights_root)
        return

    from transformers import AutoImageProcessor, AutoModelForImageClassification

    for repo_id, dest in missing:
        print(f"Downloading {repo_id} -> {dest} ...")
        dest.mkdir(parents=True, exist_ok=True)
        processor = AutoImageProcessor.from_pretrained(repo_id)
        model = AutoModelForImageClassification.from_pretrained(
            repo_id, attn_implementation="eager"
        )
        processor.save_pretrained(str(dest))
        model.save_pretrained(str(dest))
        print(f"Saved {dest}")


if __name__ == "__main__":
    main()
