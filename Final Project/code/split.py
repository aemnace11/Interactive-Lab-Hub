"""Split data/raw into data/split/train and data/split/val by object, so one can never lands in both.

python split.py
"""
import os
import re
import shutil

import config

NAME = re.compile(r"^o(\d+)_")


# photos grouped by object; a photo without an o## name (e.g. a copied scan) is its own object
def group_by_object(folder):
    groups = {}
    for p in sorted(folder.glob("*.jpg")):
        m = NAME.match(p.name)
        key = f"o{int(m.group(1)):04d}" if m else f"x_{p.stem}"
        groups.setdefault(key, []).append(p)
    return groups


def place(src, dest_dir):
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / src.name
    try:
        os.link(src, dest)
    except OSError:
        shutil.copy2(src, dest)


# rebuild data/split; returns its path
def make_split(quiet=False):
    if not config.RAW_DIR.exists():
        raise SystemExit(f"no photos yet: {config.RAW_DIR} is missing (run capture.py first)")
    if config.SPLIT_DIR.exists():
        shutil.rmtree(config.SPLIT_DIR)
    rows, skipped = [], []
    for folder in sorted(d for d in config.RAW_DIR.iterdir() if d.is_dir()):
        groups = group_by_object(folder)
        ids = sorted(groups)
        if len(ids) < config.MIN_OBJECTS:
            skipped.append((folder.name, len(ids)))
            continue
        n_val = max(1, round(len(ids) * config.VAL_SHARE))
        val_ids = {ids[min(len(ids) - 1, int((i + 0.5) * len(ids) / n_val))] for i in range(n_val)}
        counts = {"train": 0, "val": 0}
        for oid, files in groups.items():
            part = "val" if oid in val_ids else "train"
            for f in files:
                place(f, config.SPLIT_DIR / part / folder.name)
            counts[part] += len(files)
        rows.append((folder.name, len(ids), len(ids) - n_val, n_val, counts["train"], counts["val"]))
    if not quiet:
        print(f"{'class':15} {'objects':>7} {'train':>12} {'val':>12}")
        for name, n, tr_o, va_o, tr_p, va_p in rows:
            print(f"{name:15} {n:7} {tr_p:5} ({tr_o:2} obj) {va_p:5} ({va_o:2} obj)")
        for name, n in skipped:
            print(f"{name:15} skipped: {n} object(s), needs {config.MIN_OBJECTS}+")
        print(f"total: {sum(r[4] for r in rows)} train photos, {sum(r[5] for r in rows)} val photos")
    if len(rows) < 2:
        raise SystemExit("need at least 2 classes with photos to train")
    unknown = [r[0] for r in rows if r[0] not in config.CLASS_BIN]
    if unknown:
        print(f"warning: {unknown} not in CLASS_BIN (config.py); they will count as {config.FALLBACK_BIN}")
    return config.SPLIT_DIR


if __name__ == "__main__":
    make_split()
