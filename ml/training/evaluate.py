"""Model comparison & evaluation script for trained checkpoints in ml/weights/."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import torch
from torch.utils.data import DataLoader
from torchvision import datasets

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from ml.models.architectures import build_model
from ml.training.train import evaluate_loader, get_transforms


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate and compare trained deepfake models.")
    parser.add_argument("--data-dir", default="ml/data/processed/test")
    parser.add_argument("--weights-dir", default="ml/weights")
    parser.add_argument("--batch-size", type=int, default=16)
    args = parser.parse_args()

    test_dir = Path(args.data_dir)
    if not test_dir.is_dir():
        raise FileNotFoundError(f"Test dataset directory not found: {test_dir}")

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    _, eval_tf = get_transforms(224)
    test_ds = datasets.ImageFolder(test_dir, transform=eval_tf)
    fake_idx = test_ds.class_to_idx["fake"]
    loader = DataLoader(test_ds, batch_size=args.batch_size, shuffle=False, num_workers=2)

    weights_dir = Path(args.weights_dir)
    report: dict[str, dict] = {}

    for arch in ("cnn_baseline", "efficientnet_b0", "vit_experiment"):
        ckpt_path = weights_dir / f"{arch}_deepfake.pt"
        if not ckpt_path.is_file():
            report[arch] = {"status": "not_trained", "message": f"Missing checkpoint {ckpt_path}"}
            continue
        model = build_model(arch, num_classes=2, pretrained=False).to(device)
        ckpt = torch.load(ckpt_path, map_location=device, weights_only=False)
        model.load_state_dict(ckpt["state_dict"])
        metrics = evaluate_loader(model, loader, device, fake_idx)
        report[arch] = {"status": "evaluated", "metrics": metrics}

    print(json.dumps(report, indent=2))
    out_path = weights_dir / "model_comparison.json"
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Saved comparison report to {out_path}")


if __name__ == "__main__":
    main()
