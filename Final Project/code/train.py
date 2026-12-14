"""Train the classifier on data/raw, export it for the Pi, and check it on held-out objects.

python train.py                  split, train, export, check (about 20 min on the Pi for ~450 photos)
python train.py --epochs 40      train longer
python train.py --device mps     train on a Mac (then copy models/ to the Pi)
python train.py --check          only rerun the check on the current model
"""
import argparse
import shutil
import time
from collections import Counter
from pathlib import Path

import cv2

import classifier
import config
import rules
import split


def next_name():
    nums = [int(p.name[1:]) for p in config.RUNS_DIR.glob("v*") if p.name[1:].isdigit()]
    return f"v{max(nums, default=0) + 1}"


def train(epochs, device, name):
    from ultralytics import YOLO

    model = YOLO(config.BASE_MODEL)
    model.train(
        data=str(config.SPLIT_DIR),
        epochs=epochs,
        imgsz=config.IMGSZ,
        batch=config.BATCH,
        device=device,
        workers=config.WORKERS,
        patience=config.PATIENCE,
        flipud=0.5,
        project=str(config.RUNS_DIR),
        name=name,
        exist_ok=True,
        plots=True,
    )
    return model.trainer.save_dir


def export(best, name):
    from ultralytics import YOLO

    out = YOLO(str(best)).export(format="ncnn", imgsz=config.IMGSZ)
    config.MODELS_DIR.mkdir(parents=True, exist_ok=True)
    keep = config.MODELS_DIR / f"{name}_ncnn_model"
    for dest in (keep, config.MODEL_PATH):
        if dest.exists():
            shutil.rmtree(dest)
        shutil.copytree(out, dest)
    return keep


# run the model on every val photo and count what the device would do
def check(model_path=None, out_file=None):
    model_path = model_path or (config.MODEL_PATH if config.MODEL_PATH.exists() else config.MODEL_PT)
    val = config.SPLIT_DIR / "val"
    if not val.exists():
        print("no val photos (run python split.py)")
        return
    m = classifier.load(model_path)
    rows = []
    for cls_dir in sorted(d for d in val.iterdir() if d.is_dir()):
        for f in sorted(cls_dir.glob("*.jpg")):
            rows.append((cls_dir.name, classifier.probs(m, cv2.imread(str(f)))))
    if not rows:
        print("no val photos")
        return
    top = lambda p: max(p, key=p.get)
    items = [(t, p) for t, p in rows if t != config.EMPTY]
    empties = [(t, p) for t, p in rows if t == config.EMPTY]
    alone = alone_ok = asked = fixable = unsure = bin_ok = 0
    for t, p in items:
        d = rules.decide(p)
        truth_bin = rules.bin_of(t)
        bin_ok += d["bin"] == truth_bin
        q = d["question"]
        if q is None and d["sure"]:
            alone += 1
            alone_ok += d["bin"] == truth_bin
        elif q is not None:
            asked += 1
            fixable += any((k == "class" and v == t) or (k == "bin" and v == truth_bin) for k, v in (q["yes"], q["no"]))
        else:
            unsure += 1
    mixups = Counter((t, top(p)) for t, p in rows if top(p) != t).most_common(6)
    pct = lambda a, b: f"{100 * a / b:.0f}%" if b else "-"
    lines = [
        f"Check on {len(rows)} val photos (objects the model never trained on), model {Path(model_path).name}",
        f"  material right       {sum(top(p) == t for t, p in rows)}/{len(rows)}  ({pct(sum(top(p) == t for t, p in rows), len(rows))})",
        f"  bin right (top)      {bin_ok}/{len(items)}  ({pct(bin_ok, len(items))})",
        f"  empty plate right    {sum(rules.is_empty(p) for _, p in empties)}/{len(empties)}",
        f"  items seen as empty  {sum(rules.is_empty(p) for _, p in items)}",
        f"  answered on its own  {alone}, right {alone_ok}  ({pct(alone_ok, alone)})",
        f"  asked a question     {asked}, a truthful answer fixes {fixable}",
        f"  unsure, said Trash   {unsure}",
        "  mix-ups: " + (", ".join(f"{t} -> {g} ({n})" for (t, g), n in mixups) or "none"),
    ]
    text = "\n".join(lines)
    print("\n" + text)
    if out_file:
        out_file.write_text(text + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--epochs", type=int, default=config.EPOCHS)
    ap.add_argument("--device", default="cpu", help="cpu on the Pi, mps on an Apple Silicon Mac")
    ap.add_argument("--no-export", action="store_true", help="skip the NCNN export")
    ap.add_argument("--check", action="store_true", help="only check the current model")
    args = ap.parse_args()

    if args.check:
        check(None, config.MODELS_DIR / "check.txt")
        return

    t0 = time.time()
    split.make_split()
    name = next_name()
    print(f"\ntraining {name} on {args.device} for up to {args.epochs} epochs...\n")
    save_dir = train(args.epochs, args.device, name)
    best = save_dir / "weights" / "best.pt"
    config.MODELS_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy2(best, config.MODEL_PT)
    model_path = config.MODEL_PT
    if not args.no_export:
        print("\nexporting to NCNN...")
        try:
            model_path = export(best, name)
            print(f"saved {model_path.name} and {config.MODEL_PATH.name}")
        except Exception as e:
            if config.MODEL_PATH.exists():
                shutil.rmtree(config.MODEL_PATH)
            print(f"NCNN export failed ({type(e).__name__}: {e}).")
            print(f"Using the plain model instead ({config.MODEL_PT.name}); whichbin.py picks it up on its own.")
    else:
        if config.MODEL_PATH.exists():
            shutil.rmtree(config.MODEL_PATH)
    check(model_path, save_dir / "check.txt")
    print(f"\ndone in {(time.time() - t0) / 60:.0f} min. Charts: {save_dir}")
    print("next: python whichbin.py")


if __name__ == "__main__":
    main()
