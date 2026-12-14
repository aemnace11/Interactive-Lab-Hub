from pathlib import Path

import numpy as np

import config


# load the exported model (or a .pt)
def load(path=None):
    from ultralytics import YOLO

    if path is None:
        path = config.MODEL_PATH if config.MODEL_PATH.exists() else config.MODEL_PT
    path = Path(path)
    if not path.exists():
        raise SystemExit(f"model not found: {path}\nTrain one first: python train.py")
    print(f"model: {path.relative_to(config.HERE) if path.is_relative_to(config.HERE) else path}")
    return YOLO(str(path), task="classify")


# image (BGR) -> {class: probability}
def probs(model, img):
    r = model(img, imgsz=config.IMGSZ, verbose=False)[0]
    p = r.probs.data
    p = p.cpu().numpy() if hasattr(p, "cpu") else np.asarray(p)
    return {r.names[i]: float(p[i]) for i in range(len(p))}


# average of several frames
def vote(model, imgs):
    ps = [probs(model, img) for img in imgs]
    return {k: float(np.mean([p[k] for p in ps])) for k in ps[0]}
