from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path
from xml.etree import ElementTree as ET

import sentencepiece as spm

RAW = Path("./data/iwslt15/raw")
CACHE = Path("./data/iwslt15")
CACHE.mkdir(parents=True, exist_ok=True)
SPM_PREFIX = CACHE / "spm16k"
VOCAB_SIZE = 16000
MAX_LEN = 128


def normalize(s: str) -> str:
    s = unicodedata.normalize("NFKC", s).strip().lower()
    s = re.sub(r"\s+", " ", s)
    return s


def load_train_tokens(path: Path) -> list[str]:
    out: list[str] = []
    pat = re.compile(r"^<.*>$")
    with path.open() as f:
        for line in f:
            line = line.rstrip("\n")
            if not line or pat.match(line):
                continue
            out.append(line)
    return out


def zip_train_files(en_path: Path, vi_path: Path):
    def talks(path: Path):
        cur = []
        for raw in path.open():
            line = raw.rstrip("\n")
            if line.startswith("<url>"):
                if cur:
                    yield cur
                cur = []
                continue
            if line.startswith("<"):
                continue
            if line:
                cur.append(line)
        if cur:
            yield cur

    en_talks = list(talks(en_path))
    vi_talks = list(talks(vi_path))
    n = min(len(en_talks), len(vi_talks))
    pairs = []
    skipped = 0
    for i in range(n):
        e, v = en_talks[i], vi_talks[i]
        m = min(len(e), len(v))
        if m == 0:
            skipped += 1
            continue
        pairs.extend(zip(e[:m], v[:m]))
    print(
        f"[p3-prep] train talks: en={len(en_talks)} vi={len(vi_talks)} "
        f"aligned={n} pairs={len(pairs)} skipped={skipped}"
    )
    return pairs


def load_xml_tokens(path: Path) -> list[str]:
    """Extract <seg id="N">...</seg> text from an IWSLT TED-talk XML file."""
    tree = ET.parse(path)
    root = tree.getroot()
    sents: list[str] = []
    for seg in root.iter("seg"):
        text = (seg.text or "").strip()
        if text:
            sents.append(text)
    return sents


def main() -> None:
    print("[p3-prep] parsing local IWSLT15 files...")
    train_pairs = zip_train_files(
        RAW / "train.tags.en-vi.en", RAW / "train.tags.en-vi.vi"
    )
    dev_en = load_xml_tokens(RAW / "IWSLT15.TED.tst2012.en-vi.en.xml")
    dev_vi = load_xml_tokens(RAW / "IWSLT15.TED.tst2012.en-vi.vi.xml")
    test_en = load_xml_tokens(RAW / "IWSLT15.TED.tst2013.en-vi.en.xml")
    test_vi = load_xml_tokens(RAW / "IWSLT15.TED.tst2013.en-vi.vi.xml")
    print(
        f"  raw sizes: train={len(train_pairs)} dev={len(dev_en)} test={len(test_en)}"
    )

    def filter_pair(en, vi):
        if not en or not vi:
            return False
        le, lv = len(en.split()), len(vi.split())
        if le == 0 or lv == 0 or le > MAX_LEN or lv > MAX_LEN:
            return False
        ratio = le / lv
        if ratio < 0.4 or ratio > 2.5:
            return False
        return True

    manifest = {
        "train": [
            (normalize(e), normalize(v))
            for e, v in train_pairs
            if filter_pair(e, v)
        ],
        "validation": [
            (normalize(e), normalize(v))
            for e, v in zip(dev_en, dev_vi)
            if filter_pair(e, v)
        ],
        "test": [
            (normalize(e), normalize(v))
            for e, v in zip(test_en, test_vi)
            if filter_pair(e, v)
        ],
    }
    for k, v in manifest.items():
        print(f"  {k}: {len(v)} pairs after filter")

    with (CACHE / "manifest.json").open("w") as f:
        json.dump(manifest, f)
    print(f"[p3-prep] wrote manifest to {CACHE / 'manifest.json'}")

    spm_train_txt = CACHE / "spm_train.txt"
    if not (SPM_PREFIX.with_suffix(".model")).exists():
        print(f"[p3-prep] writing SPM training text to {spm_train_txt}")
        with spm_train_txt.open("w") as f:
            for e, v in manifest["train"]:
                f.write(e + "\n")
                f.write(v + "\n")
        print(
            f"[p3-prep] training SentencePiece BPE (vocab={VOCAB_SIZE})..."
        )
        spm.SentencePieceTrainer.train(
            input=str(spm_train_txt),
            model_prefix=str(SPM_PREFIX),
            vocab_size=VOCAB_SIZE,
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
    sp = spm.SentencePieceProcessor()
    sp.load(str(SPM_PREFIX) + ".model")
    print(f"[p3-prep] SPM vocab size: {sp.get_piece_size()}")
    print("[p3-prep] done")


if __name__ == "__main__":
    main()
