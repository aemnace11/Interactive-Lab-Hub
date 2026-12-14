"""Which Bin? live: watch the plate, classify each new item, point the needle at its bin.

python whichbin.py                      needle + Qwiic buttons + PiTFT + terminal
python whichbin.py --tag P1             label this run's scans (user tests; see report.py)
python whichbin.py --no-dial --no-buttons --no-screen   terminal only
python whichbin.py --model models/v1_ncnn_model
python whichbin.py --sim data/split/val fake camera from photos (no webcam needed)

Answer questions with the green / red buttons or y / n + Enter (also the PiTFT's own buttons
if config.py has PITFT_BUTTONS = True). Ctrl+C to stop.
"""
import argparse
import json
import select
import sys
import time

import cv2
import numpy as np

import classifier
import config
import hardware
import rules
from camera import Camera
from screen import Screen

# tiny blurred color copy for change detection (color, so brown on gray still counts)
def small(img):
    s = cv2.resize(img, (64, 64), interpolation=cv2.INTER_AREA)
    return cv2.GaussianBlur(s, (5, 5), 0).astype(np.float32)


# number of 64x64 cells that changed in any color channel
def changed(a, b):
    return int(np.count_nonzero(np.abs(a - b).max(axis=2) > config.PIXEL_DIFF))


# counts still frames; true once the picture has settled on something new
class Settle:
    def __init__(self):
        self.prev, self.still = None, 0

    def update(self, g, reference):
        moving = self.prev is not None and changed(g, self.prev) > config.MOVING_CELLS
        self.prev = g
        self.still = 0 if moving else self.still + 1
        return self.still == config.STILL_FRAMES and (reference is None or changed(g, reference) > config.CHANGE_CELLS)


def typed_answer():
    try:
        if not select.select([sys.stdin], [], [], 0)[0]:
            return None
    except (OSError, ValueError):
        return None
    line = sys.stdin.readline().strip().lower()
    return {"y": True, "yes": True, "n": False, "no": False}.get(line)


class App:
    def __init__(self, args):
        self.args = args
        self.model = classifier.load(args.model)
        self.names = list(self.model.names.values())
        self.cam = Camera(sim=args.sim)
        self.screen = Screen(enabled=not args.no_screen, save_dir=args.save_screens)
        want_i2c = not (args.no_dial and args.no_buttons)
        self.bus = hardware.Bus.open() if want_i2c else None
        self.dial = hardware.Dial(self.bus, enabled=not args.no_dial)
        self.buttons = hardware.Buttons(self.bus, enabled=not args.no_buttons)
        self.scans = 0
        self.answered_by, self.answer_s = None, None

    def scan(self):
        frames = [self.cam.read_crop() for _ in range(config.VOTE_FRAMES)]
        return frames[len(frames) // 2], classifier.vote(self.model, frames)

    # True / False, None on timeout, "gone" if the item was taken away
    def ask(self, text, scene):
        self.screen.show(self.screen.question_view(text))
        self.dial.ask()
        self.buttons.ask()
        print(f"          asks: {text}  (green / red button, or y/n + Enter)")
        t0 = time.monotonic()
        self.answered_by, self.answer_s = None, None
        try:
            if self.args.answer:
                self.answered_by = "auto"
                return {"yes": True, "no": False}.get(self.args.answer)
            settle = Settle()
            while time.monotonic() - t0 < config.QUESTION_TIMEOUT:
                b, by = self.buttons.pressed(), "button"
                if not b and getattr(config, "PITFT_BUTTONS", False):     # off: they sit against the wall now
                    b, by = self.screen.pressed(), "pitft"
                    if b:
                        self.screen.wait_release()
                if b:
                    self.answered_by, self.answer_s = by, round(time.monotonic() - t0, 1)
                    return b == "yes"
                k = typed_answer()
                if k is not None:
                    self.answered_by, self.answer_s = "keyboard", round(time.monotonic() - t0, 1)
                    return k
                if settle.update(small(self.cam.read_crop()), scene):
                    return "gone"
            return None
        finally:
            self.buttons.idle()

    def save(self, img, probs, d, answer, final, seconds):
        day = config.SCANS_DIR / time.strftime("%Y-%m-%d")
        day.mkdir(parents=True, exist_ok=True)
        stamp = time.strftime("%H%M%S")
        name = f"{stamp}_{final[1] or 'unknown'}_{final[0]}.jpg"
        cv2.imwrite(str(day / name), img, [cv2.IMWRITE_JPEG_QUALITY, 92])
        rec = {
            "time": time.strftime("%Y-%m-%d %H:%M:%S"),
            "file": f"{day.name}/{name}",
            "probs": {k: round(v, 4) for k, v in sorted(probs.items(), key=lambda kv: -kv[1])},
            "guess_class": d["cls"],
            "guess_bin": d["bin"],
            "bin_conf": round(d["conf"], 4),
            "question": d["question"]["text"] if d["question"] else None,
            "answer": answer,
            "bin": final[0],
            "class": final[1],
            "doubt": final[2],
            "tag": self.args.tag,
            "answered_by": self.answered_by,
            "answer_s": self.answer_s,
            "seconds": seconds,
        }
        with open(config.SCANS_DIR / "scans.jsonl", "a") as f:
            f.write(json.dumps(rec) + "\n")

    def handle(self, scene):
        t_start = time.monotonic()
        self.answered_by, self.answer_s = None, None
        self.dial.look()
        self.screen.show(self.screen.busy_view(self.cam.latest_crop(160)))
        img, probs = self.scan()
        self.scans += 1
        stamp = time.strftime("%H:%M:%S")
        if rules.is_empty(probs):
            print(f"{stamp}  (plate empty)")
            self.dial.home()
            self.screen.show(self.screen.idle_view(self.cam.latest_crop(160)))
            return
        d = rules.decide(probs)
        ranked = sorted(((p, c) for c, p in probs.items() if c != config.EMPTY), reverse=True)[:2]
        guess = " / ".join(f"{c} {p * 100:.0f}%" for p, c in ranked)
        print(f"{stamp}  {guess}")
        answer = None
        if d["question"]:
            answer = self.ask(d["question"]["text"], scene)
            if answer == "gone":
                print("          item taken away")
                self.dial.home()
                self.screen.show(self.screen.idle_view(self.cam.latest_crop(160)))
                return
            print(f"          answer: {'yes' if answer else 'no' if answer is False else 'none'}")
        final = rules.resolve(d, answer)
        b, cls, doubt = final
        note = "greasy" if d["question"] and d["question"].get("keep_class") and answer and b != d["bin"] else None
        name = config.BINS.get(b, (b, None))[0].upper()
        print(f"          -> {name}" + ("   (not sure: trash to be safe)" if doubt else ""))
        self.dial.point(b)
        self.screen.show(self.screen.result_view(b, cls, d["conf"], doubt, note))
        self.save(img, probs, d, answer if answer != "gone" else None, final, round(time.monotonic() - t_start, 1))

    def run(self):
        print(f"model classes: {', '.join(self.names)}")
        if config.EMPTY not in self.names:
            print("warning: no 'empty' class, so a bare plate gets a bin too (fix: python capture.py empty)")
        if self.args.tag:
            print(f"tagging scans as {self.args.tag}")
        print("watching the plate. Set one item down and pull your hand away. Ctrl+C to stop.\n")
        self.dial.home()
        self.buttons.idle()
        self.screen.show(self.screen.idle_view(self.cam.latest_crop(160)))
        settle, last_scene = Settle(), None
        while True:
            g = small(self.cam.read_crop())
            if settle.update(g, last_scene):
                self.handle(g)
                last_scene = g
                settle = Settle()
                if self.args.max_scans and self.scans >= self.args.max_scans:
                    return


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", help=f"default {config.MODEL_PATH.relative_to(config.HERE)}")
    ap.add_argument("--no-screen", action="store_true")
    ap.add_argument("--no-dial", action="store_true", help="don't drive the needle")
    ap.add_argument("--no-buttons", action="store_true", help="don't use the Qwiic buttons")
    ap.add_argument("--tag", help="label saved scans, e.g. P1 for participant 1")
    ap.add_argument("--sim", help="fake camera from a folder of photos")
    ap.add_argument("--answer", choices=["yes", "no", "none"], help=argparse.SUPPRESS)
    ap.add_argument("--max-scans", type=int, default=0, help=argparse.SUPPRESS)
    ap.add_argument("--save-screens", help=argparse.SUPPRESS)
    args = ap.parse_args()
    app = App(args)
    try:
        app.run()
    except KeyboardInterrupt:
        print("\nstopped")
    finally:
        app.dial.close()
        app.buttons.off()
        app.screen.off()
        app.cam.close()


if __name__ == "__main__":
    main()
