
from __future__ import annotations

import argparse
import math
import time
from pathlib import Path

import sentencepiece as spm
import torch
import torch.nn as nn
from torch.amp import autocast
from torch.utils.data import DataLoader, Dataset

from common import JsonLogger, get_device, plot_curves, set_seed


# ----------------------------------------------------------------------
# Tokenizer (SentencePiece BPE)
# ----------------------------------------------------------------------


def train_spm(sentences_path: Path, model_prefix: Path, vocab_size: int) -> None:
    model_prefix.parent.mkdir(parents=True, exist_ok=True)
    spm.SentencePieceTrainer.train(
        input=str(sentences_path),
        model_prefix=str(model_prefix),
        vocab_size=vocab_size,
        model_type="bpe",
        character_coverage=0.9995,
        pad_id=0,
        unk_id=1,
        bos_id=2,
        eos_id=3,
        input_sentence_size=200_000,
        shuffle_input_sentence=True,
        train_extremely_large_corpus=False,
    )


# ----------------------------------------------------------------------
# Dataset
# ----------------------------------------------------------------------


class TranslationDataset(Dataset):
    def __init__(self, src: list[list[int]], tgt: list[list[int]]):
        assert len(src) == len(tgt)
        self.src = src
        self.tgt = tgt

    def __len__(self) -> int:
        return len(self.src)

    def __getitem__(self, i: int):
        return self.src[i], self.tgt[i]


def collate(batch, pad_id: int):
    src, tgt = zip(*batch)
    src_lens = [len(s) for s in src]
    tgt_lens = [len(t) for t in tgt]
    src_max = max(src_lens)
    tgt_max = max(tgt_lens)
    B = len(batch)
    src_pad = torch.full((B, src_max), pad_id, dtype=torch.long)
    tgt_pad = torch.full((B, tgt_max), pad_id, dtype=torch.long)
    for i, (s, t) in enumerate(zip(src, tgt)):
        src_pad[i, : len(s)] = torch.tensor(s, dtype=torch.long)
        tgt_pad[i, : len(t)] = torch.tensor(t, dtype=torch.long)
    return src_pad, tgt_pad


# ----------------------------------------------------------------------
# Model
# ----------------------------------------------------------------------


class PositionalEncoding(nn.Module):
    def __init__(self, d_model: int, max_len: int = 512):
        super().__init__()
        pe = torch.zeros(max_len, d_model)
        position = torch.arange(0, max_len).unsqueeze(1).float()
        div = torch.exp(
            torch.arange(0, d_model, 2).float() * (-math.log(10000.0) / d_model)
        )
        pe[:, 0::2] = torch.sin(position * div)
        pe[:, 1::2] = torch.cos(position * div)
        self.register_buffer("pe", pe.unsqueeze(0))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return x + self.pe[:, : x.size(1)]


class TransformerNMT(nn.Module):
    def __init__(
        self,
        vocab_size: int,
        d_model: int = 256,
        n_heads: int = 4,
        d_ff: int = 512,
        n_enc: int = 3,
        n_dec: int = 3,
        dropout: float = 0.1,
        pad_id: int = 0,
        max_len: int = 256,
    ) -> None:
        super().__init__()
        self.pad_id = pad_id
        self.emb = nn.Embedding(vocab_size, d_model, padding_idx=pad_id)
        self.pos = PositionalEncoding(d_model, max_len)
        self.dropout = nn.Dropout(dropout)
        enc_layer = nn.TransformerEncoderLayer(
            d_model=d_model,
            nhead=n_heads,
            dim_feedforward=d_ff,
            dropout=dropout,
            activation="relu",
            batch_first=True,
            norm_first=True,
        )
        dec_layer = nn.TransformerDecoderLayer(
            d_model=d_model,
            nhead=n_heads,
            dim_feedforward=d_ff,
            dropout=dropout,
            activation="relu",
            batch_first=True,
            norm_first=True,
        )
        self.encoder = nn.TransformerEncoder(enc_layer, num_layers=n_enc)
        self.decoder = nn.TransformerDecoder(dec_layer, num_layers=n_dec)
        self.out = nn.Linear(d_model, vocab_size, bias=False)
        self._init_weights()
        self.d_model = d_model

    def _init_weights(self) -> None:
        for p in self.parameters():
            if p.dim() > 1:
                nn.init.xavier_uniform_(p)

    def _causal_mask(self, L: int, device: torch.device) -> torch.Tensor:
        return torch.triu(
            torch.ones(L, L, device=device, dtype=torch.bool), diagonal=1
        )

    def encode(self, src: torch.Tensor, src_pad_mask: torch.Tensor):
        x = self.emb(src) * math.sqrt(self.d_model)
        x = self.dropout(self.pos(x))
        memory = self.encoder(x, src_key_padding_mask=src_pad_mask)
        return memory

    def decode_step(
        self, tgt: torch.Tensor, memory: torch.Tensor, src_pad_mask: torch.Tensor
    ) -> torch.Tensor:
        y = self.emb(tgt) * math.sqrt(self.d_model)
        y = self.dropout(self.pos(y))
        causal = self._causal_mask(tgt.size(1), tgt.device)
        out = self.decoder(
            y,
            memory,
            tgt_mask=causal,
            memory_key_padding_mask=src_pad_mask,
        )
        return self.out(out)

    def forward(
        self,
        src: torch.Tensor,
        tgt_in: torch.Tensor,
        src_pad_mask: torch.Tensor,
        tgt_pad_mask: torch.Tensor,
    ) -> torch.Tensor:
        memory = self.encode(src, src_pad_mask)
        return self.decode_step(tgt_in, memory, src_pad_mask)


# ----------------------------------------------------------------------
# Data preparation
# ----------------------------------------------------------------------


def prepare_iwslt15(
    cache_dir: str,
    spm_prefix: Path,
    spm_train_txt: Path,
    vocab_size: int,
    max_len: int,
):
    """Load local IWSLT15 manifest.json, train/use SPM, encode pairs.

    Run p3_prepare.py first to produce manifest.json and spm16k.model.
    """
    import json as _json

    manifest_path = Path(cache_dir) / "manifest.json"
    if not manifest_path.exists():
        raise FileNotFoundError(
            f"{manifest_path} not found. Run p3_prepare.py first."
        )
    with manifest_path.open() as f:
        manifest = _json.load(f)
    for k, v in manifest.items():
        print(f"[p3] {k}: {len(v)} pairs")

    spm_model = spm_prefix.with_suffix(".model")
    if not spm_model.exists():
        spm_train_txt.parent.mkdir(parents=True, exist_ok=True)
        with spm_train_txt.open("w") as f:
            for e, v in manifest["train"]:
                f.write(e + "\n")
                f.write(v + "\n")
        print(f"[p3] training SentencePiece BPE (vocab={vocab_size})...")
        train_spm(spm_train_txt, spm_prefix, vocab_size)
    sp = spm.SentencePieceProcessor()
    sp.load(str(spm_model))
    print(f"[p3] SPM vocab size: {sp.get_piece_size()}")

    bos, eos, pad, unk = sp.bos_id(), sp.eos_id(), sp.pad_id(), sp.unk_id()

    def encode(pairs):
        src_ids, tgt_ids = [], []
        for e, v in pairs:
            s = sp.encode(e, out_type=int)
            t = sp.encode(v, out_type=int)
            s = s[:max_len]
            t = t[: max_len - 2]
            t = [bos] + t + [eos]
            src_ids.append(s)
            tgt_ids.append(t)
        return src_ids, tgt_ids

    enc = {k: encode(manifest[k]) for k in ["train", "validation", "test"]}
    sizes = {k: len(enc[k][0]) for k in enc}
    print(f"[p3] encoded sizes: {sizes}")
    return enc, sp, (bos, eos, pad, unk)


# ----------------------------------------------------------------------
# Noam schedule
# ----------------------------------------------------------------------


class NoamScheduler:
    """lr = d_model^-0.5 * min(step^-0.5, step * warmup^-1.5).

    step() must be called BEFORE optim.step() so the LR is correct on
    the very first update.
    """

    def __init__(self, optim, d_model: int, warmup: int):
        self.optim = optim
        self.d_model = d_model
        self.warmup = warmup
        self.step_num = 0
        # Pre-compute the step-1 LR so the first optim.step() uses the
        # correct warmup-rate value instead of the initial 1.0.
        self._set_lr(1)

    def _set_lr(self, step: int) -> None:
        lr = (
            self.d_model ** -0.5
            * min(step ** -0.5, step * self.warmup ** -1.5)
        )
        for g in self.optim.param_groups:
            g["lr"] = lr

    def step(self) -> None:
        self.step_num += 1
        self._set_lr(self.step_num)


# ----------------------------------------------------------------------
# Training
# ----------------------------------------------------------------------


def make_batches(enc_data, batch_size: int, shuffle: bool, pad_id: int):
    src_ids, tgt_ids = enc_data
    # Bucket by source length to reduce padding overhead.
    order = sorted(range(len(src_ids)), key=lambda i: len(src_ids[i]))
    if shuffle:
        # Shuffle within buckets to avoid periodic patterns.
        import random

        random.shuffle(order)
    for s in range(0, len(order), batch_size):
        chunk = order[s : s + batch_size]
        # Build padded tensors directly to avoid jagged-list -> tensor issues.
        src_batch = [src_ids[i] for i in chunk]
        tgt_batch = [tgt_ids[i] for i in chunk]
        src_lens = [len(x) for x in src_batch]
        tgt_lens = [len(x) for x in tgt_batch]
        src_max = max(src_lens)
        tgt_max = max(tgt_lens)
        B = len(chunk)
        src_t = torch.full((B, src_max), pad_id, dtype=torch.long)
        tgt_t = torch.full((B, tgt_max), pad_id, dtype=torch.long)
        for i, (sx, tx) in enumerate(zip(src_batch, tgt_batch)):
            src_t[i, : len(sx)] = torch.tensor(sx, dtype=torch.long)
            tgt_t[i, : len(tx)] = torch.tensor(tx, dtype=torch.long)
        yield src_t, tgt_t


@torch.no_grad()
def greedy_decode(model, src, src_pad_mask, bos, eos, max_len: int):
    model.eval()
    memory = model.encode(src, src_pad_mask)
    B = src.size(0)
    ys = torch.full((B, 1), bos, dtype=torch.long, device=src.device)
    finished = torch.zeros(B, dtype=torch.bool, device=src.device)
    for _ in range(max_len - 1):
        logits = model.decode_step(ys, memory, src_pad_mask)
        nxt = logits[:, -1].argmax(-1)
        ys = torch.cat([ys, nxt.unsqueeze(1)], dim=1)
        finished |= nxt == eos
        if finished.all():
            break
    return ys


@torch.no_grad()
def compute_bleu(model, ds_loader, sp, bos, eos, pad, device, max_len: int):
    import sacrebleu

    model.eval()
    refs, hyps = [], []
    for src, tgt in ds_loader:
        src = src.to(device)
        tgt = tgt.to(device)
        src_pad_mask = src == pad
        out = greedy_decode(model, src, src_pad_mask, bos, eos, max_len)
        for b in range(out.size(0)):
            ids = out[b].tolist()
            # Trim at first eos (or end-of-sequence).
            if eos in ids:
                ids = ids[: ids.index(eos)]
            # Drop the leading BOS.
            if ids and ids[0] == bos:
                ids = ids[1:]
            hyps.append(sp.decode(ids))
        for b in range(tgt.size(0)):
            ids = tgt[b].tolist()
            if eos in ids:
                ids = ids[: ids.index(eos)]
            if ids and ids[0] == bos:
                ids = ids[1:]
            refs.append(sp.decode(ids))
    bleu = sacrebleu.corpus_bleu(hyps, [refs])
    return bleu.score, refs[:3], hyps[:3]


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--epochs", type=int, default=10)
    p.add_argument("--batch-size", type=int, default=64)
    p.add_argument("--d-model", type=int, default=256)
    p.add_argument("--n-heads", type=int, default=4)
    p.add_argument("--d-ff", type=int, default=512)
    p.add_argument("--n-layers", type=int, default=3)
    p.add_argument("--dropout", type=float, default=0.1)
    p.add_argument("--vocab-size", type=int, default=16000)
    p.add_argument("--max-len", type=int, default=128)
    p.add_argument("--lr-warmup", type=int, default=4000)
    p.add_argument("--label-smooth", type=float, default=0.0)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--data-cache", type=str, default="./data/iwslt15")
    p.add_argument(
        "--spm-prefix", type=str, default="./data/iwslt15/spm16k"
    )
    p.add_argument(
        "--spm-train-txt", type=str, default="./data/iwslt15/spm_train.txt"
    )
    p.add_argument("--log-path", type=str, default="./logs/p3_metrics.json")
    p.add_argument(
        "--ckpt-path", type=str, default="./checkpoints/p3_transformer.pt"
    )
    p.add_argument(
        "--loss-plot", type=str, default="./report/figures/p3_loss.png"
    )
    p.add_argument(
        "--bleu-plot", type=str, default="./report/figures/p3_bleu.png"
    )
    args = p.parse_args()

    set_seed(args.seed)
    device = get_device()
    print(f"[p3] device={device}")

    Path(args.ckpt_path).parent.mkdir(parents=True, exist_ok=True)
    logger = JsonLogger(args.log_path)

    enc_data, sp, (bos, eos, pad, unk) = prepare_iwslt15(
        args.data_cache,
        Path(args.spm_prefix),
        Path(args.spm_train_txt),
        args.vocab_size,
        args.max_len,
    )

    model = TransformerNMT(
        vocab_size=sp.get_piece_size(),
        d_model=args.d_model,
        n_heads=args.n_heads,
        d_ff=args.d_ff,
        n_enc=args.n_layers,
        n_dec=args.n_layers,
        dropout=args.dropout,
        pad_id=pad,
        max_len=args.max_len + 16,
    ).to(device)
    n_params = sum(p.numel() for p in model.parameters())
    print(f"[p3] params={n_params:,}")

    optim = torch.optim.Adam(
        model.parameters(), lr=1.0, betas=(0.9, 0.98), eps=1e-9
    )
    sched = NoamScheduler(optim, args.d_model, args.lr_warmup)
    crit = nn.CrossEntropyLoss(ignore_index=pad, label_smoothing=args.label_smooth)

    history: list[dict] = []
    best_bleu = 0.0
    val_src, val_tgt = enc_data["validation"]

    for epoch in range(1, args.epochs + 1):
        model.train()
        t0 = time.time()
        loss_sum = 0.0
        nb = 0
        use_amp = False  # FP16 autocast is unstable with Pre-LN + label smoothing on small data
        for src, tgt in make_batches(
            enc_data["train"], args.batch_size, shuffle=True, pad_id=pad
        ):
            src_t = src.to(device, non_blocking=True)
            tgt_t = tgt.to(device, non_blocking=True)
            tgt_in = tgt_t[:, :-1]
            tgt_out = tgt_t[:, 1:]
            src_pad_mask = src_t == pad
            tgt_pad_mask = tgt_in == pad
            optim.zero_grad(set_to_none=True)
            with autocast(device_type="cuda", enabled=use_amp and device.type == "cuda"):
                logits = model(src_t, tgt_in, src_pad_mask, tgt_pad_mask)
                loss = crit(
                    logits.reshape(-1, logits.size(-1)), tgt_out.reshape(-1)
                )
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            sched.step()
            optim.step()
            loss_sum += loss.item()
            nb += 1

        train_loss = loss_sum / max(nb, 1)
        # Compute val BLEU on a small subset for speed (full tst2013 too slow per epoch).
        n_eval = min(200, len(val_src))
        eval_data = (
            val_src[:n_eval],
            [[bos] + t + [eos] for t in val_tgt[:n_eval]],
        )
        eval_ds = TranslationDataset(*eval_data)
        eval_loader = DataLoader(
            eval_ds,
            batch_size=args.batch_size,
            shuffle=False,
            collate_fn=lambda b: collate(b, pad),
            num_workers=0,
        )
        val_bleu, _, _ = compute_bleu(
            model, eval_loader, sp, bos, eos, pad, device, args.max_len
        )
        dt = time.time() - t0
        rec = {
            "epoch": epoch,
            "train_loss": train_loss,
            "val_bleu": val_bleu,
            "lr": optim.param_groups[0]["lr"],
            "sec": dt,
        }
        history.append(rec)
        logger.log(rec)
        print(
            f"[p3] ep{epoch:02d} train_loss={train_loss:.4f} "
            f"val_bleu={val_bleu:.2f} ({dt:.1f}s)"
        )
        if val_bleu > best_bleu:
            best_bleu = val_bleu
            torch.save(
                {
                    "model": model.state_dict(),
                    "bleu": val_bleu,
                    "epoch": epoch,
                    "config": vars(args),
                },
                args.ckpt_path,
            )

    # Final evaluation on the full test set with the best checkpoint.
    state = torch.load(args.ckpt_path, map_location=device, weights_only=False)
    model.load_state_dict(state["model"])
    test_data = enc_data["test"]
    test_ds = TranslationDataset(*test_data)
    test_loader = DataLoader(
        test_ds,
        batch_size=args.batch_size,
        shuffle=False,
        collate_fn=lambda b: collate(b, pad),
        num_workers=0,
    )
    test_bleu, sample_refs, sample_hyps = compute_bleu(
        model, test_loader, sp, bos, eos, pad, device, args.max_len
    )
    print(f"[p3] TEST BLEU (tst2013) = {test_bleu:.2f}")
    print("[p3] sample translations:")
    for r, h in zip(sample_refs, sample_hyps):
        print(f"  REF: {r}")
        print(f"  HYP: {h}")
        print()

    history.append({"epoch": args.epochs + 1, "test_bleu": test_bleu})

    plot_curves(
        history,
        args.loss_plot,
        title="Problem 3: training loss",
        y_keys=("train_loss",),
        ylabel="loss",
    )
    plot_curves(
        history,
        args.bleu_plot,
        title="Problem 3: validation BLEU",
        y_keys=("val_bleu",),
        ylabel="BLEU",
    )
    print(
        f"[p3] done. logs={args.log_path} ckpt={args.ckpt_path} "
        f"test_bleu={test_bleu:.2f}"
    )


if __name__ == "__main__":
    main()
