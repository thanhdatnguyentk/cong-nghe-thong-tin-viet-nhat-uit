from __future__ import annotations

import argparse
import time
from pathlib import Path

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.amp import GradScaler, autocast
from torch.optim.lr_scheduler import ReduceLROnPlateau
from torch.utils.data import DataLoader, Dataset

from common import JsonLogger, get_device, plot_curves, set_seed


# ----------------------------------------------------------------------
# Tokenizer
# ----------------------------------------------------------------------


def train_wordpiece(corpus_iter, vocab_size: int, min_freq: int, save_path: Path):
    from tokenizers import Tokenizer
    from tokenizers.models import WordPiece
    from tokenizers.pre_tokenizers import Whitespace
    from tokenizers.trainers import WordPieceTrainer

    tok = Tokenizer(WordPiece(unk_token="[UNK]"))
    tok.pre_tokenizer = Whitespace()
    trainer = WordPieceTrainer(
        vocab_size=vocab_size,
        min_frequency=min_freq,
        special_tokens=["[PAD]", "[UNK]", "[CLS]", "[SEP]"],
    )
    tok.train_from_iterator(corpus_iter, trainer=trainer)
    save_path.parent.mkdir(parents=True, exist_ok=True)
    tok.save(str(save_path))
    return tok


def load_or_train_tokenizer(texts, cache: Path, vocab_size: int, min_freq: int):
    from tokenizers import Tokenizer

    if cache.exists():
        return Tokenizer.from_file(str(cache))
    return train_wordpiece((t for t in texts), vocab_size, min_freq, cache)


def encode_batch(tok, texts, max_len: int, pad_id: int):
    encs = tok.encode_batch(texts)
    ids_batch, mask_batch = [], []
    for enc in encs:
        ids = enc.ids[:max_len]
        mask = enc.attention_mask[:max_len]
        pad = max_len - len(ids)
        if pad > 0:
            ids = ids + [pad_id] * pad
            mask = mask + [0] * pad
        ids_batch.append(ids)
        mask_batch.append(mask)
    return torch.tensor(ids_batch, dtype=torch.long), torch.tensor(
        mask_batch, dtype=torch.long
    )


# ----------------------------------------------------------------------
# Dataset / Model
# ----------------------------------------------------------------------


class IMDBTensor(Dataset):
    """Holds pre-tokenized (input_ids, attention_mask, label) tensors."""

    def __init__(self, ids: torch.Tensor, mask: torch.Tensor, labels: torch.Tensor):
        self.ids = ids
        self.mask = mask
        self.labels = labels

    def __len__(self) -> int:
        return self.ids.size(0)

    def __getitem__(self, idx: int):
        return self.ids[idx], self.mask[idx], self.labels[idx]


class AttentionPool(nn.Module):
    """Single learnable query vector attends over the sequence length."""

    def __init__(self, dim: int):
        super().__init__()
        self.q = nn.Parameter(torch.randn(dim))

    def forward(self, x: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
        # x: (B, L, D), mask: (B, L) with 1 for real tokens.
        scores = (x @ self.q) / (x.size(-1) ** 0.5)  # (B, L)
        scores = scores.masked_fill(mask == 0, -1e4)
        w = torch.softmax(scores, dim=1)  # (B, L)
        return torch.einsum("bl,bld->bd", w, x)


class BiLSTMAttn(nn.Module):
    def __init__(
        self,
        vocab_size: int,
        emb_dim: int = 200,
        hidden: int = 128,
        num_layers: int = 2,
        dropout: float = 0.4,
        pad_id: int = 0,
    ) -> None:
        super().__init__()
        self.emb = nn.Embedding(vocab_size, emb_dim, padding_idx=pad_id)
        self.lstm = nn.LSTM(
            emb_dim,
            hidden,
            num_layers=num_layers,
            batch_first=True,
            dropout=dropout if num_layers > 1 else 0.0,
            bidirectional=True,
        )
        self.attn = AttentionPool(hidden * 2)
        self.dropout = nn.Dropout(dropout)
        self.fc = nn.Linear(hidden * 2, 1)
        self.pad_id = pad_id
        # Init
        nn.init.normal_(self.emb.weight, mean=0.0, std=0.1)
        with torch.no_grad():
            self.emb.weight[pad_id].zero_()

    def forward(self, ids: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
        x = self.emb(ids)
        out, _ = self.lstm(x)
        pooled = self.attn(out, mask)
        return self.fc(self.dropout(pooled)).squeeze(-1)


# ----------------------------------------------------------------------
# Training
# ----------------------------------------------------------------------


def evaluate(model, loader, device):
    model.eval()
    correct = 0
    total = 0
    loss_sum = 0.0
    with torch.no_grad():
        for ids, mask, y in loader:
            ids = ids.to(device, non_blocking=True)
            mask = mask.to(device, non_blocking=True)
            y = y.to(device, non_blocking=True)
            with autocast(device_type="cuda", enabled=device.type == "cuda"):
                logit = model(ids, mask)
                loss = F.binary_cross_entropy_with_logits(logit, y.float())
            loss_sum += loss.item() * y.size(0)
            pred = (logit > 0).long()
            correct += (pred == y).sum().item()
            total += y.numel()
    return loss_sum / total, correct / total


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--epochs", type=int, default=10)
    p.add_argument("--batch-size", type=int, default=64)
    p.add_argument("--lr", type=float, default=1e-3)
    p.add_argument("--max-len", type=int, default=300)
    p.add_argument("--vocab-size", type=int, default=30000)
    p.add_argument("--min-freq", type=int, default=5)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--val-size", type=int, default=5000)
    p.add_argument("--data-cache", type=str, default="./data/imdb")
    p.add_argument(
        "--tokenizer-path", type=str, default="./data/imdb/wordpiece.json"
    )
    p.add_argument("--log-path", type=str, default="./logs/p2_metrics.json")
    p.add_argument(
        "--ckpt-path", type=str, default="./checkpoints/p2_bilstm.pt"
    )
    p.add_argument(
        "--loss-plot", type=str, default="./report/figures/p2_loss.png"
    )
    p.add_argument(
        "--acc-plot", type=str, default="./report/figures/p2_acc.png"
    )
    args = p.parse_args()

    set_seed(args.seed)
    device = get_device()
    print(f"[p2] device={device}")

    Path(args.ckpt_path).parent.mkdir(parents=True, exist_ok=True)
    Path(args.data_cache).mkdir(parents=True, exist_ok=True)
    logger = JsonLogger(args.log_path)

    # ---- Data --------------------------------------------------------
    from datasets import load_dataset

    print("[p2] loading IMDb...")
    ds = load_dataset(
        "stanfordnlp/imdb", cache_dir=args.data_cache
    )
    train_texts = list(ds["train"]["text"])
    train_labels = list(ds["train"]["label"])
    test_texts = list(ds["test"]["text"])
    test_labels = list(ds["test"]["label"])
    # Val split
    rng = torch.Generator().manual_seed(args.seed)
    perm = torch.randperm(len(train_texts), generator=rng).tolist()
    val_idx = set(perm[: args.val_size])
    tr_texts = [t for i, t in enumerate(train_texts) if i not in val_idx]
    tr_labels = [y for i, y in enumerate(train_labels) if i not in val_idx]
    va_texts = [train_texts[i] for i in val_idx]
    va_labels = [train_labels[i] for i in val_idx]

    # ---- Tokenizer ---------------------------------------------------
    print("[p2] training/loading WordPiece tokenizer...")
    tok = load_or_train_tokenizer(
        train_texts + test_texts,
        Path(args.tokenizer_path),
        args.vocab_size,
        args.min_freq,
    )
    pad_id = tok.token_to_id("[PAD]")
    actual_vocab = tok.get_vocab_size()
    print(f"[p2] vocab size={actual_vocab} pad_id={pad_id}")

    print("[p2] encoding corpora...")
    tr_ids, tr_mask = encode_batch(tok, tr_texts, args.max_len, pad_id)
    tr_y = torch.tensor(tr_labels, dtype=torch.long)
    va_ids, va_mask = encode_batch(tok, va_texts, args.max_len, pad_id)
    va_y = torch.tensor(va_labels, dtype=torch.long)
    te_ids, te_mask = encode_batch(tok, test_texts, args.max_len, pad_id)
    te_y = torch.tensor(test_labels, dtype=torch.long)
    print(
        f"[p2] train={tr_ids.size(0)} val={va_ids.size(0)} test={te_ids.size(0)} "
        f"seq_len={args.max_len}"
    )

    train_loader = DataLoader(
        IMDBTensor(tr_ids, tr_mask, tr_y),
        batch_size=args.batch_size,
        shuffle=True,
        num_workers=2,
        pin_memory=True,
        drop_last=True,
    )
    val_loader = DataLoader(
        IMDBTensor(va_ids, va_mask, va_y),
        batch_size=args.batch_size * 2,
        shuffle=False,
        num_workers=2,
        pin_memory=True,
    )
    test_loader = DataLoader(
        IMDBTensor(te_ids, te_mask, te_y),
        batch_size=args.batch_size * 2,
        shuffle=False,
        num_workers=2,
        pin_memory=True,
    )

    # ---- Model -------------------------------------------------------
    model = BiLSTMAttn(
        vocab_size=actual_vocab, pad_id=pad_id
    ).to(device)
    print(
        f"[p2] params={sum(p.numel() for p in model.parameters()):,}"
    )

    optim = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=1e-5)
    sched = ReduceLROnPlateau(optim, factor=0.5, patience=2, mode="max")
    scaler = GradScaler("cuda", enabled=device.type == "cuda")
    crit = nn.BCEWithLogitsLoss()

    history: list[dict] = []
    best_val = 0.0
    best_test = 0.0
    patience_left = 3
    for epoch in range(1, args.epochs + 1):
        model.train()
        t0 = time.time()
        loss_sum = 0.0
        n = 0
        for ids, mask, y in train_loader:
            ids = ids.to(device, non_blocking=True)
            mask = mask.to(device, non_blocking=True)
            y = y.to(device, non_blocking=True)
            optim.zero_grad(set_to_none=True)
            with autocast(device_type="cuda", enabled=device.type == "cuda"):
                logit = model(ids, mask)
                loss = crit(logit, y.float())
            scaler.scale(loss).backward()
            scaler.unscale_(optim)
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            scaler.step(optim)
            scaler.update()
            loss_sum += loss.item() * y.size(0)
            n += y.size(0)

        train_loss = loss_sum / n
        val_loss, val_acc = evaluate(model, val_loader, device)
        test_loss, test_acc = evaluate(model, test_loader, device)
        dt = time.time() - t0
        rec = {
            "epoch": epoch,
            "train_loss": train_loss,
            "val_loss": val_loss,
            "val_acc": val_acc,
            "test_loss": test_loss,
            "test_acc": test_acc,
            "lr": optim.param_groups[0]["lr"],
            "sec": dt,
        }
        history.append(rec)
        logger.log(rec)
        print(
            f"[p2] ep{epoch:02d} train_loss={train_loss:.4f} "
            f"val_loss={val_loss:.4f} val_acc={val_acc*100:.2f}% "
            f"test_acc={test_acc*100:.2f}% ({dt:.1f}s)"
        )
        sched.step(val_acc)
        if val_acc > best_val:
            best_val = val_acc
            best_test = test_acc
            patience_left = 3
            torch.save(
                {
                    "model": model.state_dict(),
                    "val_acc": val_acc,
                    "test_acc": test_acc,
                    "epoch": epoch,
                },
                args.ckpt_path,
            )
        else:
            patience_left -= 1
            if patience_left <= 0:
                print("[p2] early stop")
                break

    print(f"[p2] best val_acc={best_val*100:.2f}% test_acc={best_test*100:.2f}%")
    plot_curves(
        history,
        args.loss_plot,
        title="Problem 2: training & validation loss",
        y_keys=("train_loss", "val_loss"),
        ylabel="loss",
    )
    plot_curves(
        history,
        args.acc_plot,
        title="Problem 2: validation & test accuracy",
        y_keys=("val_acc", "test_acc"),
        ylabel="accuracy",
    )
    print(f"[p2] done. logs={args.log_path} ckpt={args.ckpt_path}")


if __name__ == "__main__":
    main()
