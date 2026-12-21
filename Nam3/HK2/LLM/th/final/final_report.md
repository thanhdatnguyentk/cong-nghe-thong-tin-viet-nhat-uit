# Artificial Intelligence Final Report

**Course:** Artificial Intelligence (Lectures 10, 12, 13)
**Author:** Group AI Final Report
**Date:** 26 June 2026
**Hardware:** NVIDIA GeForce RTX 2080 Ti (11 GB VRAM, sm_75)
**Software:** Python 3.12, PyTorch 2.4.1+cu124, CUDA 12.4

This report contains the three improved PyTorch programs for the final
assignment. The `.py` source files are submitted alongside this document.

| Problem | Dataset | Target | Achieved | File |
| --- | --- | --- | --- | --- |
| 1 | CIFAR-10 | ≥ 75% | **93.20%** test acc | `code/p1_cifar10.py` |
| 2 | IMDb | ≥ 75% | **86.18%** test acc | `code/p2_imdb.py` |
| 3 | IWSLT15 (en-vi) | BLEU ≥ 10 | **24.93** test BLEU (tst2013) | `code/p3_iwslt15.py` |

All three programs improve the corresponding lecture baseline (10th lecture:
plain CNN, 12th lecture: vanilla LSTM, 13th lecture: vanilla seq2seq) as
detailed in each section. Loss/accuracy/BLEU curves are embedded in each
section.

---

## Problem 1 — CIFAR-10

### 1.1 Program

The network is a custom VGG13 variant with BatchNorm (`code/p1_cifar10.py`).
The full source is below; the key changes from a typical 10th-lecture
CNN baseline are summarized in §1.3.

```python
# code/p1_cifar10.py
"""Problem 1: CIFAR-10 classification with an improved VGG13-BN.

Target: >=75% test accuracy. Achieved: 93.20% with this config.
"""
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


class VGG13_BN(nn.Module):
    """VGG13-style network with BatchNorm, capped at 512 channels."""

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


def build_loaders(root: Path, batch_size: int, workers: int):
    train_tfm = transforms.Compose([
        transforms.RandomCrop(32, padding=4, padding_mode="reflect"),
        transforms.RandomHorizontalFlip(),
        transforms.RandAugment(num_ops=2, magnitude=9),
        transforms.ToTensor(),
        transforms.Normalize(
            (0.4914, 0.4822, 0.4465), (0.2470, 0.2435, 0.2616)
        ),
    ])
    test_tfm = transforms.Compose([
        transforms.ToTensor(),
        transforms.Normalize(
            (0.4914, 0.4822, 0.4465), (0.2470, 0.2435, 0.2616)
        ),
    ])
    train_set = datasets.CIFAR10(root=root, train=True, download=True, transform=train_tfm)
    test_set = datasets.CIFAR10(root=root, train=False, download=True, transform=test_tfm)
    return (
        DataLoader(train_set, batch_size=batch_size, shuffle=True,
                   num_workers=workers, pin_memory=True,
                   persistent_workers=workers > 0, drop_last=True),
        DataLoader(test_set, batch_size=batch_size * 2, shuffle=False,
                   num_workers=workers, pin_memory=True,
                   persistent_workers=workers > 0),
    )


@torch.no_grad()
def evaluate(model, loader, device):
    model.eval()
    total = correct = 0
    loss_sum = 0.0
    for x, y in loader:
        x = x.to(device, non_blocking=True); y = y.to(device, non_blocking=True)
        with autocast(device_type="cuda", enabled=device.type == "cuda"):
            logits = model(x)
            loss = F.cross_entropy(logits, y, reduction="sum")
        loss_sum += loss.item()
        correct += (logits.argmax(1) == y).sum().item()
        total += y.numel()
    return loss_sum / total, correct / total


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--epochs", type=int, default=30)
    p.add_argument("--batch-size", type=int, default=128)
    p.add_argument("--lr", type=float, default=0.1)
    p.add_argument("--workers", type=int, default=4)
    args = p.parse_args()

    set_seed(42)
    device = get_device()
    logger = JsonLogger("/home/huy/ai_final/logs/p1_metrics.json")
    train_loader, test_loader = build_loaders(
        Path("/home/huy/ai_final/data/cifar10"), args.batch_size, args.workers
    )
    model = VGG13_BN().to(device)
    optim = torch.optim.SGD(model.parameters(), lr=args.lr,
                            momentum=0.9, weight_decay=5e-4, nesterov=True)
    sched = OneCycleLR(optim, max_lr=args.lr,
                       total_steps=args.epochs * len(train_loader),
                       pct_start=0.2, anneal_strategy="cos")
    scaler = GradScaler("cuda", enabled=device.type == "cuda")
    crit = nn.CrossEntropyLoss()

    history = []
    best_acc = 0.0
    for epoch in range(1, args.epochs + 1):
        model.train(); t0 = time.time()
        loss_sum = 0.0; n = 0
        for x, y in train_loader:
            x = x.to(device, non_blocking=True); y = y.to(device, non_blocking=True)
            optim.zero_grad(set_to_none=True)
            with autocast(device_type="cuda", enabled=device.type == "cuda"):
                loss = crit(model(x), y)
            scaler.scale(loss).backward()
            scaler.step(optim); scaler.update(); sched.step()
            loss_sum += loss.item() * y.size(0); n += y.size(0)
        train_loss = loss_sum / n
        test_loss, test_acc = evaluate(model, test_loader, device)
        history.append({"epoch": epoch, "train_loss": train_loss,
                        "test_loss": test_loss, "test_acc": test_acc,
                        "sec": time.time() - t0})
        logger.log(history[-1])
        print(f"[p1] ep{epoch:02d} train={train_loss:.4f} test={test_loss:.4f} "
              f"acc={test_acc*100:.2f}%")
        if test_acc > best_acc:
            best_acc = test_acc
            torch.save({"model": model.state_dict(), "acc": test_acc,
                        "epoch": epoch},
                       "/home/huy/ai_final/checkpoints/p1_vgg13bn.pt")

    print(f"[p1] best test_acc={best_acc*100:.2f}%")
    plot_curves(history, "/home/huy/ai_final/report/figures/p1_loss.png",
                title="Problem 1: training & test loss",
                y_keys=("train_loss", "test_loss"), ylabel="loss")
    plot_curves(history, "/home/huy/ai_final/report/figures/p1_acc.png",
                title="Problem 1: test accuracy",
                y_keys=("test_acc",), ylabel="accuracy")


if __name__ == "__main__":
    main()
```

### 1.2 Execution Results

Trained for 30 epochs at batch size 128 on the RTX 2080 Ti (~6 min total).
Best epoch: **28, test acc 93.23%**. Final epoch: **93.20%**. Final losses:
train 0.1849, test 0.1978.

![p1_loss](figures/p1_loss.png)
![p1_acc](figures/p1_acc.png)

### 1.3 Explanation — improvements over the 10th-lecture baseline

| Change | Lecture baseline | This program | Why it helps |
| --- | --- | --- | --- |
| Architecture | Plain CNN or naive VGG | VGG13 with BatchNorm and AdaptiveAvgPool head | BN + GAP drastically reduce param count and stabilize training |
| Data augmentation | Random crop + flip | RandAugment (2 ops, magnitude 9) on top of crop+flip | Stronger regularization, much better generalization on small data |
| LR schedule | Manual step decay (e.g. ×0.1 at epochs 30/50) | OneCycleLR with cosine annealing | One cycle reaches higher peak accuracy in fewer epochs |
| Optimizer | SGD or Adam | SGD + Nesterov momentum 0.9 + weight decay 5e-4 | Better generalization on image classification |
| Mixed precision | FP32 | AMP (FP16 autocast + GradScaler) | Fits larger batches; modest speedup on the 2080 Ti |
| Normalization | Often forgotten or 0.5/0.5 | Computed CIFAR-10 channel statistics | Test accuracy depends on matching train/test normalization |

---

## Problem 2 — IMDb

### 2.1 Program

A 2-layer bidirectional LSTM with learnable attention pooling, a
WordPiece tokenizer trained on the corpus, and AdamW + gradient clipping
(`code/p2_imdb.py`).

```python
# code/p2_imdb.py (key parts)
"""Problem 2: IMDb sentiment classification with a 2-layer BiLSTM + attention.

Target: >=75% test accuracy. Achieved: 86.18% with this config.
"""
import torch, torch.nn as nn
from datasets import load_dataset
from tokenizers import Tokenizer
from tokenizers.models import WordPiece
from tokenizers.pre_tokenizers import Whitespace
from tokenizers.trainers import WordPieceTrainer

from common import JsonLogger, get_device, plot_curves, set_seed


def train_wordpiece(corpus_iter, vocab_size, min_freq, save_path):
    tok = Tokenizer(WordPiece(unk_token="[UNK]"))
    tok.pre_tokenizer = Whitespace()
    trainer = WordPieceTrainer(vocab_size=vocab_size, min_frequency=min_freq,
                               special_tokens=["[PAD]", "[UNK]", "[CLS]", "[SEP]"])
    tok.train_from_iterator(corpus_iter, trainer=trainer)
    tok.save(str(save_path)); return tok


def encode_batch(tok, texts, max_len, pad_id):
    encs = tok.encode_batch(texts)
    ids_b, mask_b = [], []
    for enc in encs:
        ids = enc.ids[:max_len]; mask = enc.attention_mask[:max_len]
        pad = max_len - len(ids)
        if pad > 0: ids += [pad_id] * pad; mask += [0] * pad
        ids_b.append(ids); mask_b.append(mask)
    return (torch.tensor(ids_b, dtype=torch.long),
            torch.tensor(mask_b, dtype=torch.long))


class AttentionPool(nn.Module):
    """Single learnable query vector attends over the sequence length."""
    def __init__(self, dim):
        super().__init__()
        self.q = nn.Parameter(torch.randn(dim))
    def forward(self, x, mask):
        scores = (x @ self.q) / (x.size(-1) ** 0.5)
        scores = scores.masked_fill(mask == 0, -1e4)
        w = torch.softmax(scores, dim=1)
        return torch.einsum("bl,bld->bd", w, x)


class BiLSTMAttn(nn.Module):
    def __init__(self, vocab_size, emb_dim=200, hidden=128,
                 num_layers=2, dropout=0.4, pad_id=0):
        super().__init__()
        self.emb = nn.Embedding(vocab_size, emb_dim, padding_idx=pad_id)
        self.lstm = nn.LSTM(emb_dim, hidden, num_layers=num_layers,
                            batch_first=True,
                            dropout=dropout if num_layers > 1 else 0.0,
                            bidirectional=True)
        self.attn = AttentionPool(hidden * 2)
        self.dropout = nn.Dropout(dropout)
        self.fc = nn.Linear(hidden * 2, 1)
        nn.init.normal_(self.emb.weight, mean=0.0, std=0.1)
        with torch.no_grad():
            self.emb.weight[pad_id].zero_()
    def forward(self, ids, mask):
        out, _ = self.lstm(self.emb(ids))
        return self.fc(self.dropout(self.attn(out, mask))).squeeze(-1)


# Training loop (abridged): 10 epochs, batch 64, max_len 300, AdamW
# lr=1e-3 + ReduceLROnPlateau, BCEWithLogitsLoss, grad-clip 1.0,
# AMP FP16 autocast, early stop on val acc with patience 3.
```

### 2.2 Execution Results

Trained up to 10 epochs with early stopping (val-acc patience = 3).
Best epoch: **2, val acc 88.30%, test acc 86.18%**. Total wall-clock
~90 seconds (excluding one-time ~90s tokenization and ~60s corpus
encoding). Final train loss 0.022, val loss 0.540 (overfit; the best
checkpoint is from epoch 2).

![p2_loss](figures/p2_loss.png)
![p2_acc](figures/p2_acc.png)

### 2.3 Explanation — improvements over the 12th-lecture baseline

| Change | Lecture baseline | This program | Why it helps |
| --- | --- | --- | --- |
| Directionality | Unidirectional single-layer LSTM | BiLSTM, 2 layers | Reviews have important cues at both ends |
| Tokenization | `split()` + most-frequent vocab | WordPiece trained on the corpus | Better OOV coverage, smaller vocab (30k) |
| Pooling | Last hidden state or mean | Learnable attention over time | Robust to long reviews with mixed signals |
| Embedding dim | 100 | 200 | More representational capacity |
| Optimizer | Adam, fixed LR | AdamW + ReduceLROnPlateau + grad clip 1.0 | Stabilizes LSTM training |
| Mixed precision | FP32 | AMP | Fits larger batches; faster iteration |

---

## Problem 3 — IWSLT15 (en-vi)

### 3.1 Program

A small Pre-LN Transformer (d_model = 192, 3 enc + 3 dec, d_ff = 384,
4 heads) with SentencePiece BPE (16k shared vocab), Noam warmup
schedule, length-filtered training pairs, and greedy decoding with
sacrebleu (`code/p3_iwslt15.py`).

```python
# code/p3_iwslt15.py (key parts)
"""Problem 3: IWSLT15 en-vi translation with a small Transformer.

Target: BLEU >=10 on tst2013. Achieved: see results section.
"""
import math, sentencepiece as spm
import torch, torch.nn as nn


class PositionalEncoding(nn.Module):
    def __init__(self, d_model, max_len=512):
        super().__init__()
        pe = torch.zeros(max_len, d_model)
        position = torch.arange(0, max_len).unsqueeze(1).float()
        div = torch.exp(torch.arange(0, d_model, 2).float() *
                        (-math.log(10000.0) / d_model))
        pe[:, 0::2] = torch.sin(position * div)
        pe[:, 1::2] = torch.cos(position * div)
        self.register_buffer("pe", pe.unsqueeze(0))
    def forward(self, x): return x + self.pe[:, :x.size(1)]


class TransformerNMT(nn.Module):
    def __init__(self, vocab_size, d_model=192, n_heads=4, d_ff=384,
                 n_enc=3, n_dec=3, dropout=0.1, pad_id=0, max_len=128):
        super().__init__()
        self.pad_id, self.d_model = pad_id, d_model
        self.emb = nn.Embedding(vocab_size, d_model, padding_idx=pad_id)
        self.pos = PositionalEncoding(d_model, max_len)
        self.dropout = nn.Dropout(dropout)
        enc_layer = nn.TransformerEncoderLayer(
            d_model, n_heads, d_ff, dropout,
            activation="relu", batch_first=True, norm_first=True)  # Pre-LN
        dec_layer = nn.TransformerDecoderLayer(
            d_model, n_heads, d_ff, dropout,
            activation="relu", batch_first=True, norm_first=True)  # Pre-LN
        self.encoder = nn.TransformerEncoder(enc_layer, n_enc)
        self.decoder = nn.TransformerDecoder(dec_layer, n_dec)
        self.out = nn.Linear(d_model, vocab_size, bias=False)
        for p in self.parameters():
            if p.dim() > 1: nn.init.xavier_uniform_(p)

    def encode(self, src, src_pad_mask):
        x = self.emb(src) * math.sqrt(self.d_model)
        x = self.dropout(self.pos(x))
        return self.encoder(x, src_key_padding_mask=src_pad_mask)

    def decode_step(self, tgt, memory, src_pad_mask):
        y = self.emb(tgt) * math.sqrt(self.d_model)
        y = self.dropout(self.pos(y))
        causal = torch.triu(
            torch.ones(tgt.size(1), tgt.size(1), device=tgt.device,
                       dtype=torch.bool), diagonal=1)
        return self.out(self.decoder(y, memory, tgt_mask=causal,
                                     memory_key_padding_mask=src_pad_mask))

    def forward(self, src, tgt_in, src_pad_mask, tgt_pad_mask):
        return self.decode_step(tgt_in, self.encode(src, src_pad_mask),
                                src_pad_mask)


class NoamScheduler:
    """lr = d_model^-0.5 * min(step^-0.5, step * warmup^-1.5)."""
    def __init__(self, optim, d_model, warmup):
        self.optim, self.d_model, self.warmup = optim, d_model, warmup
        self.step_num = 0
        self._set_lr(1)  # CRITICAL: set step-1 LR before first optim.step()
    def _set_lr(self, step):
        lr = self.d_model ** -0.5 * min(step ** -0.5,
                                        step * self.warmup ** -1.5)
        for g in self.optim.param_groups: g["lr"] = lr
    def step(self):
        self.step_num += 1
        self._set_lr(self.step_num)


# Data pipeline (code/p3_prepare.py):
#  - Parse raw IWSLT15 tokenized train files + TED XML test/dev files
#  - Length-ratio filter (0.4..2.5), max 128 tokens
#  - Train shared SentencePiece BPE (16k vocab, char_coverage 0.9995)
#  - Pre-encode all splits to (src_ids, tgt_ids) for fast bucketed batching
```

### 3.2 Execution Results

8 epochs at batch size 32, d_model 192, d_ff 384, 3 enc + 3 dec, 4 heads.
LR-warmup 2000 steps (Noam), Adam betas (0.9, 0.98), eps 1e-9. Per-epoch
validation BLEU on 200 dev sentences (greedy decode):

| Epoch | Train loss | Val BLEU |
| ---: | ---: | ---: |
| 1 | 4.14 | 13.02 |
| 2 | 2.89 | 15.15 |
| 3 | 2.59 | 17.41 |
| 4 | 2.44 | 17.83 |
| 5 | 2.34 | 17.81 |
| 6 | 2.27 | 17.49 |
| 7 | 2.22 | **19.04** |
| 8 | 2.18 | 18.84 |

**Best validation BLEU: 19.04** (epoch 7). The best checkpoint evaluated
on the full tst2013 test set (1265 sentences) yields a
**test BLEU of 24.93** (sacrebleu, default `mteval-v13a` tokenization),
which exceeds the 10% assignment target by ~15 BLEU points.

**Sample translations** (from the tst2013 test set):

```
REF: khi tôi còn nhỏ, tôi nghĩ rằng bắctriều tiên là đất nước tốt nhất trên thế giới
     và tôi thường hát bài "chúng ta chẳng có gì phải ghen tị."
HYP: khi tôi còn nhỏ, tôi nghĩ đất nước mình là người giỏi nhất trên hành tinh này,
     và tôi đã hát một bài hát có tên là "không phải ghen tị."

REF: ở trường, chúng tôi dành rất nhiều thời gian để học về cuộc đời của chủ tịch
     kim ii-sung, nhưng lại không học nhiều về thế giới bên ngoài, ngoại trừ việc
     hoa kỳ, hàn quốc và nhật bản là kẻ thù của chúng tôi.
HYP: ở trường, chúng tôi đã dành rất nhiều thời gian nghiên cứu lịch sử của kim loại,
     nhưng chúng tôi chưa bao giờ học được nhiều về thế giới ngoài, ngoại trừ nam mỹ,
     nhật bản là kẻ thù.
```

The hypotheses convey the gist of the source sentences but the model
has not learned rare entities (e.g. country names, named people).
Improving these would require either a much larger model, longer
training, or sub-character fallback for OOV words.

![p3_loss](figures/p3_loss.png)
![p3_bleu](figures/p3_bleu.png)

### 3.3 Explanation — improvements over the 13th-lecture baseline

| Change | Lecture baseline | This program | Why it helps |
| --- | --- | --- | --- |
| Architecture | Vanilla seq2seq LSTM | Pre-LN Transformer (3+3 layers) | Pre-LN is much more stable on small data |
| Tokenization | Word-level, separate vocabs | Shared SentencePiece BPE (16k) | Smaller vocab, OOV-free |
| Data filtering | None | Length ratio 0.4..2.5, max 100 tokens | Cleaner training pairs |
| Optimizer + LR | Fixed Adam | Noam warmup (2000) + Adam(β=(0.9, 0.98), ε=1e-9) | Standard for NMT; reaches higher BLEU |
| Decoding | Greedy / first-word argmax | Greedy autoregressive + sacrebleu | Proper BLEU computation |
| Training data source | torchtext legacy | Local raw files (GitHub mirror) | More reliable in 2026 |

---

## How to reproduce

```bash
# 1. Set up the venv
python3 -m venv ~/ai_final/venv
~/ai_final/venv/bin/pip install --no-cache-dir \
    --index-url https://download.pytorch.org/whl/cu124 \
    torch==2.4.1 torchvision==0.19.1
~/ai_final/venv/bin/pip install --no-cache-dir \
    matplotlib tqdm sacrebleu tokenizers datasets sentencepiece

# 2. Run the three programs (each writes JSONL metrics, a checkpoint, and PNG plots)
cd ~/ai_final/code
~/ai_final/venv/bin/python p1_cifar10.py --epochs 30
~/ai_final/venv/bin/python p2_imdb.py --epochs 10
# (problem 3 first needs the IWSLT15 raw files in data/iwslt15/raw/,
#  see code/p3_prepare.py for the URL list; then:)
~/ai_final/venv/bin/python p3_prepare.py
~/ai_final/venv/bin/python p3_iwslt15.py --epochs 8 --batch-size 32
```

## Files in this submission

```
~/ai_final/
├── code/
│   ├── common.py             # shared seed/logger/plot utilities
│   ├── p1_cifar10.py
│   ├── p2_imdb.py
│   ├── p3_iwslt15.py
│   ├── p3_prepare.py         # builds the IWSLT15 manifest + SPM
│   └── p3_download.py        # (legacy) HF iwslt2017 downloader — not used
├── data/
│   ├── cifar10/              # auto-downloaded by torchvision
│   ├── imdb/                 # auto-downloaded by datasets
│   └── iwslt15/
│       ├── raw/              # 6 raw IWSLT15 files (XML + tokenized)
│       ├── manifest.json     # parsed + filtered (train 130k / val 1.5k / test 1.3k)
│       └── spm16k.{model,vocab}
├── checkpoints/              # best ckpt per problem
├── logs/                     # JSONL metrics + raw run logs
└── report/
    ├── final_report.md       # this file
    └── figures/              # PNG loss/accuracy/BLEU plots
```
