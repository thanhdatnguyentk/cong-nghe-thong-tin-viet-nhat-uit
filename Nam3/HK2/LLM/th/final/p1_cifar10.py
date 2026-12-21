from __future__ import annotations

import argparse
import time
from pathlib import Path

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.amp import GradScaler, autocast
from torch.optim.lr_scheduler import OneCycleLR
from torch.utils.data import DataLoader
from torchvision import datasets, transforms

from common import JsonLogger, get_device, plot_curves, set_seed


# ----------------------------------------------------------------------
# Model
# ----------------------------------------------------------------------


class VGG13_BN(nn.Module):
    """VGG13-style network with BatchNorm, capped at 512 channels.

    Adapted for 32x32 CIFAR inputs (no aggressive early downsampling).
    """

    cfg = [64, 64, "M", 128, 128, "M", 256, 256, "M", 512, 512, "M"]

    def __init__(self, num_classes: int = 10) -> None:
        super().__init__()
        layers: list[nn.Module] = []
        in_ch = 3
        for v in self.cfg:
            if v == "M":
                layers.append(nn.MaxPool2d(2, 2))
            else:
                layers += [
                    nn.Conv2d(in_ch, v, 3, padding=1, bias=False),
                    nn.BatchNorm2d(v),
                    nn.ReLU(inplace=True),
                ]
                in_ch = v
        self.features = nn.Sequential(*layers)
        self.head = nn.Sequential(
            nn.AdaptiveAvgPool2d(1),
            nn.Flatten(),
            nn.Dropout(0.5),
            nn.Linear(512, num_classes),
        )
        self._init_weights()

    def _init_weights(self) -> None:
        for m in self.modules():
            if isinstance(m, nn.Conv2d):
                nn.init.kaiming_normal_(
                    m.weight, mode="fan_out", nonlinearity="relu"
                )
            elif isinstance(m, nn.BatchNorm2d):
                nn.init.ones_(m.weight)
                nn.init.zeros_(m.bias)
            elif isinstance(m, nn.Linear):
                nn.init.zeros_(m.bias)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.head(self.features(x))


# ----------------------------------------------------------------------
# Training
# ----------------------------------------------------------------------


def build_loaders(root: Path, batch_size: int, workers: int):
    train_tfm = transforms.Compose(
        [
            transforms.RandomCrop(32, padding=4, padding_mode="reflect"),
            transforms.RandomHorizontalFlip(),
            transforms.RandAugment(num_ops=2, magnitude=9),
            transforms.ToTensor(),
            transforms.Normalize(
                (0.4914, 0.4822, 0.4465), (0.2470, 0.2435, 0.2616)
            ),
        ]
    )
    test_tfm = transforms.Compose(
        [
            transforms.ToTensor(),
            transforms.Normalize(
                (0.4914, 0.4822, 0.4465), (0.2470, 0.2435, 0.2616)
            ),
        ]
    )
    train_set = datasets.CIFAR10(
        root=root, train=True, download=True, transform=train_tfm
    )
    test_set = datasets.CIFAR10(
        root=root, train=False, download=True, transform=test_tfm
    )
    train_loader = DataLoader(
        train_set,
        batch_size=batch_size,
        shuffle=True,
        num_workers=workers,
        pin_memory=True,
        persistent_workers=workers > 0,
        drop_last=True,
    )
    test_loader = DataLoader(
        test_set,
        batch_size=batch_size * 2,
        shuffle=False,
        num_workers=workers,
        pin_memory=True,
        persistent_workers=workers > 0,
    )
    return train_loader, test_loader


@torch.no_grad()
def evaluate(model: nn.Module, loader: DataLoader, device: torch.device):
    model.eval()
    total = correct = 0
    loss_sum = 0.0
    for x, y in loader:
        x = x.to(device, non_blocking=True)
        y = y.to(device, non_blocking=True)
        with autocast(device_type="cuda", enabled=device.type == "cuda"):
            logits = model(x)
            loss = F.cross_entropy(logits, y, reduction="sum")
        loss_sum += loss.item()
        pred = logits.argmax(1)
        correct += (pred == y).sum().item()
        total += y.numel()
    return loss_sum / total, correct / total


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--epochs", type=int, default=40)
    p.add_argument("--batch-size", type=int, default=128)
    p.add_argument("--lr", type=float, default=0.1)
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--data-root", type=str, default="./data/cifar10")
    p.add_argument("--log-path", type=str, default="./logs/p1_metrics.json")
    p.add_argument(
        "--ckpt-path", type=str, default="./checkpoints/p1_vgg13bn.pt"
    )
    p.add_argument(
        "--loss-plot", type=str, default="./report/figures/p1_loss.png"
    )
    p.add_argument(
        "--acc-plot", type=str, default="./report/figures/p1_acc.png"
    )
    args = p.parse_args()

    set_seed(args.seed)
    device = get_device()
    print(f"[p1] device={device}")

    Path(args.ckpt_path).parent.mkdir(parents=True, exist_ok=True)
    logger = JsonLogger(args.log_path)

    train_loader, test_loader = build_loaders(
        Path(args.data_root), args.batch_size, args.workers
    )
    model = VGG13_BN().to(device)
    print(f"[p1] params={sum(p.numel() for p in model.parameters()):,}")

    optim = torch.optim.SGD(
        model.parameters(),
        lr=args.lr,
        momentum=0.9,
        weight_decay=5e-4,
        nesterov=True,
    )
    sched = OneCycleLR(
        optim,
        max_lr=args.lr,
        total_steps=args.epochs * len(train_loader),
        pct_start=0.2,
        anneal_strategy="cos",
    )
    scaler = GradScaler("cuda", enabled=device.type == "cuda")
    crit = nn.CrossEntropyLoss()

    history: list[dict] = []
    best_acc = 0.0
    for epoch in range(1, args.epochs + 1):
        model.train()
        t0 = time.time()
        loss_sum = 0.0
        n = 0
        for x, y in train_loader:
            x = x.to(device, non_blocking=True)
            y = y.to(device, non_blocking=True)
            optim.zero_grad(set_to_none=True)
            with autocast(device_type="cuda", enabled=device.type == "cuda"):
                logits = model(x)
                loss = crit(logits, y)
            scaler.scale(loss).backward()
            scaler.step(optim)
            scaler.update()
            sched.step()
            loss_sum += loss.item() * y.size(0)
            n += y.size(0)

        train_loss = loss_sum / n
        test_loss, test_acc = evaluate(model, test_loader, device)
        dt = time.time() - t0
        rec = {
            "epoch": epoch,
            "train_loss": train_loss,
            "test_loss": test_loss,
            "test_acc": test_acc,
            "lr": optim.param_groups[0]["lr"],
            "sec": dt,
        }
        history.append(rec)
        logger.log(rec)
        print(
            f"[p1] ep{epoch:02d} train_loss={train_loss:.4f} "
            f"test_loss={test_loss:.4f} test_acc={test_acc*100:.2f}% "
            f"({dt:.1f}s)"
        )
        if test_acc > best_acc:
            best_acc = test_acc
            torch.save(
                {"model": model.state_dict(), "acc": test_acc, "epoch": epoch},
                args.ckpt_path,
            )

    print(f"[p1] best test_acc={best_acc*100:.2f}%")
    plot_curves(
        history,
        args.loss_plot,
        title="Problem 1: training & test loss",
        y_keys=("train_loss", "test_loss"),
        ylabel="loss",
    )
    plot_curves(
        history,
        args.acc_plot,
        title="Problem 1: test accuracy",
        y_keys=("test_acc",),
        ylabel="accuracy",
    )
    print(f"[p1] done. logs={args.log_path} ckpt={args.ckpt_path}")


if __name__ == "__main__":
    main()
