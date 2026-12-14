"""Webcam for the booth: open the C270, lock its exposure and color, crop the plate.

python camera.py --lock    empty booth, lights on: find and save exposure + white balance
python camera.py --snap    save snap.jpg (whole frame) and crop.jpg (what the model sees)
python camera.py --info    list the camera and its controls
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

import cv2
import numpy as np

import config

# control names differ between kernel versions: first one found wins
NAMES = {
    "auto_exposure": ("auto_exposure", "exposure_auto"),
    "exposure": ("exposure_time_absolute", "exposure_absolute"),
    "dynamic_fps": ("exposure_dynamic_framerate", "exposure_auto_priority"),
    "auto_wb": ("white_balance_automatic", "white_balance_temperature_auto"),
    "wb": ("white_balance_temperature",),
    "gain": ("gain",),
    "power_line": ("power_line_frequency",),
}
MANUAL, AUTO = 1, 3
EXPOSURES = (10, 20, 40, 83, 166, 250, 333, 500, 666, 1000, 1333)
CTRL_LINE = re.compile(r"^\s*([a-z0-9_]+)\s+0x[0-9a-f]+\s+\(([a-z0-9]+)\)\s*:\s*(.*)$")


def _run(cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        return r.returncode, r.stdout + r.stderr
    except (OSError, subprocess.TimeoutExpired) as e:
        return 1, str(e)


def has_v4l2():
    return shutil.which("v4l2-ctl") is not None


# find the webcam's /dev/video node
def find_device():
    if config.CAMERA_DEVICE:
        return config.CAMERA_DEVICE
    if has_v4l2():
        _, out = _run(["v4l2-ctl", "--list-devices"])
        for block in out.strip().split("\n\n"):
            lines = [l.strip() for l in block.splitlines() if l.strip()]
            if not lines:
                continue
            head = lines[0].lower()
            if any(n in head for n in config.CAMERA_NAMES) or "usb" in head:
                for l in lines[1:]:
                    if l.startswith("/dev/video"):
                        return l
    return "/dev/video0"


# v4l2-ctl -l text -> {name: {type, min, max, default, value, ...}}
def parse_controls(text):
    ctrls = {}
    for line in text.splitlines():
        m = CTRL_LINE.match(line)
        if not m:
            continue
        name, kind, rest = m.groups()
        info = {"type": kind, "inactive": "inactive" in rest}
        for k, v in re.findall(r"(\w+)=(-?\d+)", rest):
            info[k] = int(v)
        ctrls[name] = info
    return ctrls


def list_controls(dev):
    code, out = _run(["v4l2-ctl", "-d", dev, "-l"])
    return parse_controls(out) if code == 0 else {}


def resolve_names(ctrls):
    return {key: next((n for n in names if n in ctrls), None) for key, names in NAMES.items()}


def set_control(dev, name, value):
    code, out = _run(["v4l2-ctl", "-d", dev, "-c", f"{name}={int(value)}"])
    if code != 0:
        print(f"camera: could not set {name}={value}: {out.strip()}")
    return code == 0


# center square of the frame, resized
def crop(frame, size=config.PHOTO_SIZE):
    h, w = frame.shape[:2]
    side = int(min(h, w) * config.CROP_SCALE)
    cx, cy = int(w * config.CROP_CENTER[0]), int(h * config.CROP_CENTER[1])
    x0 = min(max(cx - side // 2, 0), w - side)
    y0 = min(max(cy - side // 2, 0), h - side)
    return cv2.resize(frame[y0:y0 + side, x0:x0 + side], (size, size), interpolation=cv2.INTER_AREA)


# fake camera: each photo for a few seconds, the empty plate between
class SimSource:
    def __init__(self, folder, fps=15, hold=2.5, gap=1.5):
        exts = (".jpg", ".jpeg", ".png")
        files = sorted(p for p in Path(folder).rglob("*") if p.suffix.lower() in exts)
        self.empty = [p for p in files if p.parent.name == config.EMPTY]
        self.items = [p for p in files if p.parent.name != config.EMPTY] or files
        if not self.items:
            raise SystemExit(f"sim: no photos in {folder}")
        self.fps, self.hold, self.gap = fps, hold, gap
        self.t0 = time.monotonic()
        self.cache = {}
        self.rng = np.random.default_rng(0)

    def _frame(self, path):
        if path not in self.cache:
            img = cv2.imread(str(path)) if path else None
            w, h = config.FRAME_SIZE
            side = int(min(w, h) * config.CROP_SCALE)
            canvas = np.full((h, w, 3), 118, np.uint8)
            if img is not None:
                cx, cy = int(w * config.CROP_CENTER[0]), int(h * config.CROP_CENTER[1])
                x0 = min(max(cx - side // 2, 0), w - side)
                y0 = min(max(cy - side // 2, 0), h - side)
                canvas[y0:y0 + side, x0:x0 + side] = cv2.resize(img, (side, side))
            self.cache[path] = canvas
        return self.cache[path]

    def next(self):
        time.sleep(1 / self.fps)
        t = time.monotonic() - self.t0
        cycle = self.hold + self.gap
        i, phase = int(t // cycle), t % cycle
        if phase < self.gap:
            path = self.empty[i % len(self.empty)] if self.empty else None
        else:
            path = self.items[i % len(self.items)]
        f = self._frame(path).astype(np.int16)
        noise = self.rng.integers(-2, 3, f.shape, dtype=np.int16)
        return np.clip(f + noise, 0, 255).astype(np.uint8)


class Camera:
    def __init__(self, sim=None, settings=True):
        self.sim = SimSource(sim) if sim else None
        self.dev = None
        self.frame, self.seq, self.last_seq = None, 0, 0
        self.cond = threading.Condition()
        self.running = True
        if self.sim is None:
            self.dev = find_device()
            index = int(self.dev[len("/dev/video"):]) if self.dev.startswith("/dev/video") else self.dev
            api = cv2.CAP_V4L2 if sys.platform.startswith("linux") else cv2.CAP_ANY
            self.cap = cv2.VideoCapture(index, api)
            if not self.cap.isOpened():
                raise SystemExit(f"camera: cannot open {self.dev}. Is the webcam plugged into the Pi?")
            self.cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_SIZE[0])
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_SIZE[1])
            self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        self.thread = threading.Thread(target=self._loop, daemon=True)
        self.thread.start()
        self.read()
        if self.sim is None and settings:
            self.apply_saved()

    def _grab(self):
        if self.sim:
            return self.sim.next()
        ok, f = self.cap.read()
        return f if ok else None

    def _loop(self):
        while self.running:
            f = self._grab()
            if f is None:
                time.sleep(0.02)
                continue
            with self.cond:
                self.frame = f
                self.seq += 1
                self.cond.notify_all()

    # a frame newer than the last one read
    def read(self, timeout=5.0):
        with self.cond:
            if not self.cond.wait_for(lambda: self.seq > self.last_seq, timeout):
                raise SystemExit("camera: no frames. Unplug the webcam, plug it back in, and try again.")
            self.last_seq = self.seq
            return self.frame.copy()

    def read_crop(self):
        return crop(self.read())

    # newest frame without waiting (for previews)
    def latest_crop(self, size=config.PHOTO_SIZE):
        with self.cond:
            f = None if self.frame is None else self.frame.copy()
        return None if f is None else crop(f, size)

    def skip(self, n):
        for _ in range(n):
            self.read()

    def size(self):
        f = self.frame
        return (f.shape[1], f.shape[0]) if f is not None else None

    # set exposure and color from camera.json
    def apply_saved(self):
        if not config.CAMERA_FILE.exists():
            print("camera: no camera.json yet, so exposure and color are on auto (run: python camera.py --lock)")
            return False
        if not has_v4l2():
            print("camera: v4l2-ctl missing, so camera.json was not applied (run: sudo apt install -y v4l-utils)")
            return False
        data = json.loads(config.CAMERA_FILE.read_text())
        results = [set_control(self.dev, name, value) for name, value in data["controls"]]
        self.skip(10)
        return all(results)

    def close(self):
        self.running = False
        self.thread.join(timeout=1)
        if self.sim is None:
            self.cap.release()


# mean brightness and color of the middle of the crop
def plate_stats(img):
    h, w = img.shape[:2]
    px = img[h // 5:4 * h // 5, w // 5:4 * w // 5].reshape(-1, 3).astype(np.float32)
    b, g, r = px.mean(axis=0)
    return 0.114 * b + 0.587 * g + 0.299 * r, r, g, b


def measure(cam, settle=8, n=3):
    cam.skip(settle)
    return tuple(np.mean([plate_stats(cam.read_crop()) for _ in range(n)], axis=0))


def sharpness(img):
    return float(cv2.Laplacian(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), cv2.CV_64F).var())


# find exposure, gain and white balance on the empty plate, save camera.json
def lock(cam):
    if not has_v4l2():
        raise SystemExit("camera: v4l2-ctl not found. Run: sudo apt install -y v4l-utils")
    ctrls = list_controls(cam.dev)
    names = resolve_names(ctrls)
    if not names["auto_exposure"] or not names["exposure"]:
        raise SystemExit(f"camera: {cam.dev} has no exposure controls. Is CAMERA_DEVICE right in config.py?")
    dev = cam.dev
    saved = []

    # start from auto so the picture is sane
    set_control(dev, names["auto_exposure"], AUTO)
    if names["auto_wb"]:
        set_control(dev, names["auto_wb"], 1)
    if names["power_line"]:
        set_control(dev, names["power_line"], config.POWER_LINE)
    cam.skip(45)

    # white balance: the setting that makes the gray plate look gray
    if names["auto_wb"] and names["wb"]:
        set_control(dev, names["auto_wb"], 0)
        info = ctrls[names["wb"]]
        lo, hi = info.get("min", 2800), info.get("max", 6500)
        best = None
        for t in list(range(lo, hi, 300)) + [hi]:
            set_control(dev, names["wb"], t)
            gray, r, g, b = measure(cam)
            cast = abs(r - b) / max(gray, 1.0)
            if best is None or cast < best[0]:
                best = (cast, t)
        set_control(dev, names["wb"], best[1])
        saved += [(names["auto_wb"], 0), (names["wb"], best[1])]
        print(f"camera: white balance {best[1]}")

    # exposure: the closest to the target brightness
    set_control(dev, names["auto_exposure"], MANUAL)
    if names["dynamic_fps"]:
        set_control(dev, names["dynamic_fps"], 0)
    gain = names["gain"]
    if gain:
        set_control(dev, gain, ctrls[gain].get("default", 0))
    info = ctrls[names["exposure"]]
    options = [e for e in EXPOSURES if info.get("min", 1) <= e <= info.get("max", 10000)]
    tried = []
    for e in options:
        set_control(dev, names["exposure"], e)
        gray = measure(cam)[0]
        tried.append((abs(gray - config.TARGET_GRAY), e, gray))
        if gray > config.TARGET_GRAY * 1.6:
            break
    _, exposure, _ = min(tried)
    set_control(dev, names["exposure"], exposure)
    saved = [(names["auto_exposure"], MANUAL)] + ([(names["dynamic_fps"], 0)] if names["dynamic_fps"] else []) \
        + [(names["exposure"], exposure)] + saved

    # gain: fine-tune brightness
    if gain:
        lo, hi = ctrls[gain].get("min", 0), ctrls[gain].get("max", 255)
        for _ in range(7):
            mid = (lo + hi) // 2
            set_control(dev, gain, mid)
            if measure(cam)[0] < config.TARGET_GRAY:
                lo = mid + 1
            else:
                hi = mid
        set_control(dev, gain, lo)
        saved.append((gain, lo))
    if names["power_line"]:
        saved.append((names["power_line"], config.POWER_LINE))

    gray = measure(cam)[0]
    data = {"device": dev, "controls": saved, "plate_gray": round(float(gray), 1),
            "time": time.strftime("%Y-%m-%d %H:%M:%S")}
    config.CAMERA_FILE.write_text(json.dumps(data, indent=2))
    cv2.imwrite(str(config.HERE / "lock.jpg"), cam.read_crop())
    print(f"camera: exposure {exposure}, gain {dict(saved).get(gain, '-')}, plate brightness {gray:.0f} "
          f"(target {config.TARGET_GRAY})")
    print(f"camera: saved {config.CAMERA_FILE.name} and lock.jpg")
    return data


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lock", action="store_true", help="find and save exposure + white balance")
    ap.add_argument("--snap", action="store_true", help="save snap.jpg and crop.jpg")
    ap.add_argument("--info", action="store_true", help="show the camera and its controls")
    args = ap.parse_args()
    if not (args.lock or args.snap or args.info):
        ap.print_help()
        return
    if args.info:
        dev = find_device()
        print(f"camera device: {dev}")
        if has_v4l2():
            for name, info in list_controls(dev).items():
                print(f"  {name}: {info}")
        else:
            print("v4l2-ctl not found (sudo apt install -y v4l-utils)")
        return
    cam = Camera(settings=not args.lock)
    try:
        print(f"camera: {cam.dev}, frames {cam.size()[0]}x{cam.size()[1]}")
        if cam.size() != tuple(config.FRAME_SIZE):
            print(f"camera: expected {config.FRAME_SIZE[0]}x{config.FRAME_SIZE[1]}; the crop still works")
        if args.lock:
            lock(cam)
        if args.snap:
            cam.skip(10)
            frame = cam.read()
            c = crop(frame)
            cv2.imwrite(str(config.HERE / "snap.jpg"), frame)
            cv2.imwrite(str(config.HERE / "crop.jpg"), c)
            print(f"camera: saved snap.jpg and crop.jpg  brightness {plate_stats(c)[0]:.0f}  sharpness {sharpness(c):.0f}")
    finally:
        cam.close()


if __name__ == "__main__":
    main()
