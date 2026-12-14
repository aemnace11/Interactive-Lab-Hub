"""Mini PiTFT (240x135) and its two buttons. Falls back to the terminal if the screen is missing."""
import threading
import time
from pathlib import Path

import cv2
from PIL import Image, ImageDraw, ImageFont

import config

W, H = 240, 135
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
WHITE, GRAY, BLACK = (255, 255, 255), (150, 150, 150), (0, 0, 0)
YES_COLOR, NO_COLOR = (46, 160, 67), (200, 55, 55)
QUESTION_BG = (255, 205, 0)       # yellow: a question looks different from everything else
QUESTION_INK = (20, 20, 20)


def font(size, bold=False):
    try:
        return ImageFont.truetype(BOLD if bold else FONT, size)
    except OSError:
        try:
            return ImageFont.load_default(size)
        except TypeError:
            return ImageFont.load_default()


# biggest font (down to smallest) that fits the width
def fit(draw, text, max_w, largest, smallest, bold=True):
    for size in range(largest, smallest - 1, -1):
        f = font(size, bold)
        if draw.textlength(text, font=f) <= max_w:
            return f
    return font(smallest, bold)


# split text into lines that fit the width
def wrap(draw, text, f, max_w):
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if draw.textlength(trial, font=f) <= max_w or not line:
            line = trial
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def centered(draw, y, text, f, fill, x0=0, x1=W):
    w = draw.textlength(text, font=f)
    draw.text((x0 + (x1 - x0 - w) / 2, y), text, font=f, fill=fill)


def paste_thumb(img, thumb, box=(8, 8, 127)):
    if thumb is None:
        return
    x, y, s = box
    rgb = cv2.cvtColor(cv2.resize(thumb, (s, s), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)
    img.paste(Image.fromarray(rgb), (x, y))
    ImageDraw.Draw(img).rectangle((x - 1, y - 1, x + s, y + s), outline=(90, 90, 90))


# where the Yes/No buttons sit on the drawn image
def button_spots():
    left = config.SCREEN_ROTATION != 270
    top_is_a = left
    a, b = ("top", "bottom") if top_is_a else ("bottom", "top")
    yes, no = (a, b) if not config.SWAP_BUTTONS else (b, a)
    return left, yes, no


class Screen:
    def __init__(self, enabled=True, save_dir=None):
        self.disp, self.buttons = None, None
        self.lock = threading.Lock()
        self.save_dir = Path(save_dir) if save_dir else None
        self.saved = 0
        if self.save_dir:
            self.save_dir.mkdir(parents=True, exist_ok=True)
        if not enabled:
            return
        try:
            import board
            import digitalio
            from adafruit_rgb_display import st7789

            self.disp = st7789.ST7789(
                board.SPI(),
                # This Pi's SPI leaves chip-select to the program (dtoverlay=spi0-0cs),
                # so drive CE0 directly. A D5 stand-in only works when SPI drives CE0.
                cs=digitalio.DigitalInOut(board.CE0),
                dc=digitalio.DigitalInOut(board.D25),
                rst=None,
                baudrate=64000000,
                width=135,
                height=240,
                x_offset=53,
                y_offset=40,
            )
            self.light = digitalio.DigitalInOut(board.D22)
            self.light.switch_to_output(value=True)
            a = digitalio.DigitalInOut(board.D23)
            b = digitalio.DigitalInOut(board.D24)
            a.switch_to_input(pull=digitalio.Pull.UP)
            b.switch_to_input(pull=digitalio.Pull.UP)
            self.buttons = (a, b)
        except Exception as e:
            print(f"screen: off ({type(e).__name__}: {e}). Results will print here instead.")
            print("screen: if it says busy, run: sudo systemctl stop piscreen.service")
            self.disp, self.buttons = None, None

    def show(self, img):
        if self.disp is not None:
            with self.lock:
                self.disp.image(img, config.SCREEN_ROTATION)
        if self.save_dir:
            self.saved += 1
            img.save(self.save_dir / f"screen_{self.saved:03d}.png")

    # "yes", "no" or None
    def pressed(self):
        if not self.buttons:
            return None
        a, b = (not self.buttons[0].value), (not self.buttons[1].value)
        if config.SWAP_BUTTONS:
            a, b = b, a
        return "yes" if a else "no" if b else None

    def wait_release(self, timeout=2.0):
        t0 = time.monotonic()
        while self.pressed() and time.monotonic() - t0 < timeout:
            time.sleep(0.02)

    def off(self):
        if self.disp is not None:
            self.show(Image.new("RGB", (W, H), BLACK))

    # --- views ---

    def idle_view(self, thumb=None, line1="Set one", line2="item down"):
        img = Image.new("RGB", (W, H), BLACK)
        d = ImageDraw.Draw(img)
        paste_thumb(img, thumb)
        d.text((140, 14), "Which", font=font(22, True), fill=WHITE)
        d.text((140, 40), "bin?", font=font(22, True), fill=WHITE)
        d.text((140, 84), line1, font=font(15), fill=WHITE)
        d.text((140, 104), line2, font=font(15), fill=WHITE)
        return img

    def busy_view(self, thumb=None):
        return self.idle_view(thumb, "Looking", "...")

    def result_view(self, b, cls, conf, doubt=False, note=None):
        name, color = config.BINS.get(b, (b.title(), (70, 70, 70)))
        img = Image.new("RGB", (W, H), color)
        d = ImageDraw.Draw(img)
        big = fit(d, name, W - 16, 38, 24)
        if d.textlength(name, font=big) > W - 16 and " " in name:
            parts = name.split(" ", 1)
            f2 = fit(d, max(parts, key=len), W - 16, 30, 18)
            centered(d, 14, parts[0], f2, WHITE)
            centered(d, 14 + f2.size + 6, parts[1], f2, WHITE)
        else:
            centered(d, 30 - big.size // 4, name, big, WHITE)
        material = f"{cls.replace('_', ' ')} · {conf * 100:.0f}%" if cls else f"{conf * 100:.0f}%"
        if note:
            material = f"{cls.replace('_', ' ')} · {note}"
        centered(d, 84, material, fit(d, material, W - 16, 18, 12, False), WHITE)
        if doubt:
            centered(d, 110, "not sure: trash to be safe", font(13), (235, 235, 235))
        return img

    # the screen sits in the front wall, right above the YES (left) and NO (right) buttons
    def question_view(self, text):
        img = Image.new("RGB", (W, H), QUESTION_BG)
        d = ImageDraw.Draw(img)
        tag_h, gap, side = 30, 8, 6
        tag_w = (W - 2 * side - gap) // 2
        top, bottom = 6, H - tag_h - side - 6
        for size in (26, 24, 22, 20, 18, 16, 14):
            f = font(size, True)
            lines = wrap(d, text, f, W - 16)
            if len(lines) * (size + 5) - 5 <= bottom - top and all(d.textlength(t, font=f) <= W - 12 for t in lines):
                break
        y = top + (bottom - top - (len(lines) * (size + 5) - 5)) / 2
        for line in lines:
            centered(d, y, line, f, QUESTION_INK)
            y += size + 5
        ty = H - tag_h - side
        for x0, word, color in ((side, "\u2199 YES", YES_COLOR), (side + tag_w + gap, "NO \u2198", NO_COLOR)):
            d.rounded_rectangle((x0, ty, x0 + tag_w, ty + tag_h), radius=8, fill=color)
            centered(d, ty + 4, word, font(19, True), WHITE, x0, x0 + tag_w)
        return img

    def capture_view(self, thumb, cls, obj, shots, total, note=""):
        img = Image.new("RGB", (W, H), BLACK)
        d = ImageDraw.Draw(img)
        paste_thumb(img, thumb)
        d.text((140, 8), cls, font=fit(d, cls, W - 146, 17, 11), fill=WHITE)
        d.text((140, 34), f"object {obj}", font=font(15), fill=WHITE)
        d.text((140, 56), f"shots {shots}", font=font(15), fill=WHITE)
        d.text((140, 78), f"total {total}", font=font(13), fill=GRAY)
        if note:
            d.text((140, 106), note, font=fit(d, note, W - 146, 13, 9, False), fill=(250, 210, 80))
        return img
