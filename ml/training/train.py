"""Training pipeline for Baseline CNN, EfficientNet-B0, and Vision Transformer.

Usage (from project root after preparing ml/data/processed/{train,val,test}/{real,fake}):
    python ml/training/train.py --model efficientnet_b0 --epochs 15 --batch-size 16
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from torch.utils.data import DataLoader
from torchvision import datasets, transforms

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from ml.models.architectures import build_model


def set_seed(seed: int = 42) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def get_transforms(image_size: int = 224):
    train_tf = transforms.Compose(
        [
            transforms.Resize((image_size, image_size)),
            transforms.RandomHorizontalFlip(p=0.5),
            transforms.RandomRotation(degrees=8),
            transforms.ColorJitter(brightness=0.15, contrast=0.15, saturation=0.1),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
        ]
    )
    eval_tf = transforms.Compose(
        [
            transforms.Resize((image_size, image_size)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
        ]
    )
    return train_tf, eval_tf


@torch.no_grad()
def evaluate_loader(
    model: nn.Module, loader: DataLoader, device: torch.device, fake_idx: int
) -> dict:
    model.eval()
    y_true: list[int] = []
    y_pred: list[int] = []
    y_prob: list[float] = []

    for images, labels in loader:
        images = images.to(device)
        logits = model(images)
        probs = torch.softmax(logits, dim=1)
        preds = torch.argmax(probs, dim=1)

        y_true.extend((labels == fake_idx).long().cpu().tolist())
        y_pred.extend((preds == fake_idx).long().cpu().tolist())
        y_prob.extend(probs[:, fake_idx].cpu().tolist())

    cm = confusion_matrix(y_true, y_pred, labels=[0, 1])
    tn, fp, fn, tp = cm.ravel()
    fpr = float(fp / (fp + tn)) if (fp + tn) > 0 else 0.0
    fnr = float(fn / (fn + tp)) if (fn + tp) > 0 else 0.0

    try:
        auc = float(roc_auc_score(y_true, y_prob))
    except ValueError:
        auc = 0.0

    return {
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "precision": round(float(precision_score(y_true, y_pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_true, y_pred, zero_division=0)), 4),
        "f1_score": round(float(f1_score(y_true, y_pred, zero_division=0)), 4),
        "roc_auc": round(auc, 4),
        "false_positive_rate": round(fpr, 4),
        "false_negative_rate": round(fnr, 4),
        "confusion_matrix": cm.tolist(),
    }


def train(args: argparse.Namespace) -> None:
    set_seed(args.seed)
    data_dir = Path(args.data_dir)
    for split in ("train", "val"):
        if not (data_dir / split).is_dir():
            raise FileNotFoundError(
                f"Expected dataset split directory not found: {data_dir / split}. "
                "See ml/data/README.md for dataset setup instructions."
            )

    device = torch.device("cuda" if (torch.cuda.is_available() and not args.cpu) else "cpu")
    use_amp = device.type == "cuda"

    train_tf, eval_tf = get_transforms(args.image_size)
    train_ds = datasets.ImageFolder(data_dir / "train", transform=train_tf)
    val_ds = datasets.ImageFolder(data_dir / "val", transform=eval_tf)

    if "fake" not in train_ds.class_to_idx or "real" not in train_ds.class_to_idx:
        raise ValueError("Dataset folders must contain 'real' and 'fake' subdirectories.")
    fake_idx = train_ds.class_to_idx["fake"]

    train_loader = DataLoader(
        train_ds, batch_size=args.batch_size, shuffle=True, num_workers=args.workers
    )
    val_loader = DataLoader(
        val_ds, batch_size=args.batch_size, shuffle=False, num_workers=args.workers
    )

    model = build_model(args.model, num_classes=2, pretrained=args.pretrained).to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=args.epochs)
    scaler = torch.amp.GradScaler("cuda", enabled=use_amp)

    weights_dir = Path(args.weights_dir)
    weights_dir.mkdir(parents=True, exist_ok=True)
    ckpt_path = weights_dir / f"{args.model}_deepfake.pt"
    meta_path = weights_dir / f"{args.model}_deepfake.meta.json"

    best_f1 = -1.0
    best_metrics: dict = {}

    for epoch in range(1, args.epochs + 1):
        model.train()
        running_loss = 0.0
        for images, labels in train_loader:
            images = images.to(device)
            labels = labels.to(device)
            optimizer.zero_grad(set_to_none=True)
            with torch.amp.autocast("cuda", enabled=use_amp):
                logits = model(images)
                loss = criterion(logits, labels)
            scaler.scale(loss).backward()
            scaler.step(optimizer)
            scaler.update()
            running_loss += float(loss.item()) * images.size(0)

        scheduler.step()
        val_metrics = evaluate_loader(model, val_loader, device, fake_idx)
        train_loss = running_loss / max(len(train_ds), 1)
        print(
            f"Epoch {epoch}/{args.epochs} | loss={train_loss:.4f} | "
            f"val_acc={val_metrics['accuracy']:.4f} | val_f1={val_metrics['f1_score']:.4f} | "
            f"val_auc={val_metrics['roc_auc']:.4f}"
        )

        if val_metrics["f1_score"] > best_f1:
            best_f1 = val_metrics["f1_score"]
            best_metrics = val_metrics
            torch.save(
                {
                    "architecture": args.model,
                    "state_dict": model.state_dict(),
                    "class_to_idx": train_ds.class_to_idx,
                    "image_size": args.image_size,
                    "trained_at": datetime.now(timezone.utc).isoformat(),
                },
                ckpt_path,
            )

    test_metrics = None
    if (data_dir / "test").is_dir():
        test_ds = datasets.ImageFolder(data_dir / "test", transform=eval_tf)
        test_loader = DataLoader(
            test_ds, batch_size=args.batch_size, shuffle=False, num_workers=args.workers
        )
        checkpoint = torch.load(ckpt_path, map_location=device, weights_only=False)
        model.load_state_dict(checkpoint["state_dict"])
        test_metrics = evaluate_loader(model, test_loader, device, fake_idx)
        print("Test metrics:", json.dumps(test_metrics, indent=2))

    metadata = {
        "architecture": args.model,
        "dataset": str(data_dir),
        "epochs": args.epochs,
        "device": str(device),
        "class_to_idx": train_ds.class_to_idx,
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "metrics": test_metrics or best_metrics,
        "val_metrics": best_metrics,
        "test_metrics": test_metrics,
    }
    meta_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(f"Saved checkpoint: {ckpt_path}")
    print(f"Saved metadata:   {meta_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train deepfake detection model.")
    parser.add_argument(
        "--model",
        choices=["cnn_baseline", "efficientnet_b0", "vit_experiment"],
        default="efficientnet_b0",
    )
    parser.add_argument("--data-dir", default="ml/data/processed")
    parser.add_argument("--weights-dir", default="ml/weights")
    parser.add_argument("--epochs", type=int, default=15)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--image-size", type=int, default=224)
    parser.add_argument("--lr", type=float, default=3e-4)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--pretrained", action="store_true")
    parser.add_argument("--cpu", action="store_true")
    train(parser.parse_args())
