"""Take labeled photos for one class. Photos go to data/raw/<class>/.

python capture.py metal

  Enter        take a photo                     (or the PiTFT top button)
  n + Enter    next object: swap in a new item  (or the PiTFT bottom button)
  u + Enter    undo the last photo
  q + Enter    quit
"""
import argparse
import re
import threading
import time

import cv2

import config
from camera import Camera
from screen import Screen

NAME = re.compile(r"^o(\d+)_s(\d+)_")


# object numbers and photo count already in a class folder
def objects_in(folder):
    objects, count = set(), 0
    for p in folder.glob("*.jpg"):
        m = NAME.match(p.name)
        if m:
            objects.add(int(m.group(1)))
            count += 1
    return objects, count


def existing(folder):
    objects, count = objects_in(folder)
    return (max(objects) if objects else 0), count


class Session:
    def __init__(self, cls, cam, screen):
        self.cls, self.cam, self.screen = cls, cam, screen
        self.folder = config.RAW_DIR / cls
        self.folder.mkdir(parents=True, exist_ok=True)
        last_obj, self.total = existing(self.folder)
        self.obj, self.shots = last_obj + 1, 0
        self.history, self.note = [], "ready"
        self.lock = threading.Lock()
        self.running = True

    def photo(self):
        with self.lock:
            img = self.cam.read_crop()
            name = f"o{self.obj:02d}_s{self.shots + 1:02d}_{time.strftime('%H%M%S')}{int(time.time() * 1000) % 1000:03d}.jpg"
            path = self.folder / name
            cv2.imwrite(str(path), img, [cv2.IMWRITE_JPEG_QUALITY, 92])
            self.history.append(path)
            self.total += 1
            self.shots += 1
            self.note = f"saved {self.shots}"
            print(f"  saved {self.cls}/{name}   ({self.total} in {self.cls})")
            if self.cls != config.EMPTY and self.shots >= 12 and self.shots % 4 == 0:
                self.note = "new item? press n"
                print(f"  {self.shots} photos of this one object. Press n + Enter before you swap in the next item.")
            if self.cls == config.EMPTY:
                self.obj += 1
                self.shots = 0

    def next_object(self):
        with self.lock:
            if self.shots == 0:
                self.note = "take a photo first"
                print("  take at least one photo of this object first")
                return
            self.obj += 1
            self.shots = 0
            self.note = "new object"
            print(f"  object {self.obj}: swap in a different item")

    def undo(self):
        with self.lock:
            if not self.history:
                print("  nothing to undo")
                return
            path = self.history.pop()
            path.unlink(missing_ok=True)
            self.total -= 1
            m = NAME.match(path.name)
            if m and int(m.group(1)) == self.obj:
                self.shots = max(0, self.shots - 1)
            self.note = "deleted"
            print(f"  deleted {path.name}")

    # live preview on the PiTFT; its buttons take photos too
    def preview(self):
        held = None
        while self.running:
            b = self.screen.pressed() if getattr(config, "PITFT_BUTTONS", False) else None
            if b == "yes" and held != "yes":
                self.photo()
            elif b == "no" and held != "no":
                self.next_object()
            held = b
            thumb = self.cam.latest_crop(160)
            with self.lock:
                view = self.screen.capture_view(thumb, self.cls, self.obj, self.shots, self.total, self.note)
            if self.screen.disp is not None:
                self.screen.show(view)
            time.sleep(0.12)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cls", help="class name, e.g. metal (see CLASS_BIN in config.py)")
    ap.add_argument("--sim", help="fake camera from a folder of photos")
    ap.add_argument("--no-screen", action="store_true")
    args = ap.parse_args()

    cls = args.cls.strip().lower()
    if cls not in config.CLASS_BIN:
        names = ", ".join(config.CLASS_BIN)
        raise SystemExit(f"unknown class '{cls}'. Use one of: {names}\n(or add it to CLASS_BIN in config.py first)")

    cam = Camera(sim=args.sim)
    screen = Screen(enabled=not args.no_screen)
    s = Session(cls, cam, screen)
    t = threading.Thread(target=s.preview, daemon=True)
    t.start()

    print(f"\n{cls}: {s.total} photos so far. Starting object {s.obj}.")
    print("Enter = photo   n = next object   u = undo   q = quit\n")
    try:
        while True:
            try:
                line = input(f"[{cls} | object {s.obj} | {s.shots} shots] > ").strip().lower()
            except EOFError:
                break
            if line == "":
                s.photo()
            elif line == "n":
                s.next_object()
            elif line == "u":
                s.undo()
            elif line == "q":
                break
            else:
                print("  Enter, n, u or q")
    except KeyboardInterrupt:
        pass
    finally:
        s.running = False
        t.join(timeout=1)
        screen.off()
        cam.close()
        objects, total = objects_in(s.folder)
        print(f"\n{cls}: {total} photos of {len(objects)} objects")


if __name__ == "__main__":
    main()
