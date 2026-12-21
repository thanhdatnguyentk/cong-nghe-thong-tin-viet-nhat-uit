# Problem 3 — Training Guide: EN→VI Machine Translation (Transformer)

## Overview

Train a **Transformer** model (3-layer encoder/decoder, ~8.4M params) for English-to-Vietnamese translation on **IWSLT15** TED Talks data. Tokenization uses **SentencePiece BPE** (vocab=16k). Evaluation metric: **BLEU** (sacrebleu).

---

## Prerequisites

```bash
pip install torch sentencepiece sacrebleu
```

- GPU recommended (~4 min/epoch on CUDA; >1 hr/epoch on CPU)
- `common.py` must exist in the same directory (shared across P1–P3)
- Raw IWSLT15 en-vi data placed in `./data/iwslt15/raw/`

---

## Execution

### Step 1 — Data Preparation & Tokenizer Training

> **Before running:** edit `p3_prepare.py` lines 11–12 to set correct paths for `RAW` and `CACHE`.

```bash
py -3.10 p3_prepare.py
```

**Produces:** `manifest.json` (normalized/filtered pairs), `spm16k.model` (BPE tokenizer)

### Step 2 — Model Training

```bash
py -3.10 p3_iwslt15.py --epochs 10 --batch-size 64
```

---

## Hyperparameters

| Parameter | Default | Parameter | Default |
|---|---|---|---|
| `d-model` | 256 | `n-layers` | 3 |
| `n-heads` | 4 | `d-ff` | 512 |
| `dropout` | 0.1 | `lr-warmup` | 4000 |
| `vocab-size` | 16,000 | `max-len` | 128 |

Optimizer: Adam (β₁=0.9, β₂=0.98), Noam LR schedule, gradient clipping at 1.0.

---

## Outputs

| Path | Description |
|---|---|
| `./checkpoints/p3_transformer.pt` | Best checkpoint (by val BLEU) |
| `./logs/p3_metrics.json` | Per-epoch metrics |
| `./report/figures/p3_loss.png` | Training loss curve |
| `./report/figures/p3_bleu.png` | Validation BLEU curve |

---

## Reference Results

| Epoch | Train Loss | Val BLEU | | Epoch | Train Loss | Val BLEU |
|---|---|---|---|---|---|---|
| 1 | 4.1433 | 13.02 | | 5 | 2.3393 | 17.81 |
| 2 | 2.8860 | 15.15 | | 6 | 2.2729 | 17.49 |
| 3 | 2.5868 | 17.41 | | 7 | 2.2197 | **19.04** |
| 4 | 2.4365 | 17.83 | | 8 | 2.1762 | 18.84 |

**Test BLEU (tst2013) = 24.93**
