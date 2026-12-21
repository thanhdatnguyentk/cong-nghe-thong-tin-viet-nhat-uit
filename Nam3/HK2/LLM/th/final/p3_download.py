
from pathlib import Path
from datasets import load_dataset

CACHE = "./data/iwslt15"
Path(CACHE).mkdir(parents=True, exist_ok=True)

print("[p3-dl] loading IWSLT15 en-vi...")
ds = load_dataset(
    "iwslt2017",
    "iwslt2017-en-vi",
    cache_dir=CACHE,
    trust_remote_code=True,
)
for split, d in ds.items():
    n = len(d)
    cols = d.column_names
    print(f"  split={split:10s} n={n:6d} cols={cols}")
print("[p3-dl] done")
