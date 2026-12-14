"""Compare camera heights before building the booth.

Print focus_chart.pdf at 100% and tape it flat. Point the camera straight down at the
chart's center cross. At each height you try, measure from the chart up to the lens,
type that number in cm and press Enter. Type q when done: heights/sheet.jpg puts every
height side by side, including what the model actually sees.

python height_test.py
"""
import argparse
import math

import cv2
from PIL import Image, ImageDraw

import config
from camera import Camera, crop
from screen import font

DFOV = 55.0     # Logitech C270 diagonal field of view, degrees
TILE = 448      # size of each picture on the sheet


# view at a height, from the C270's field of view: (frame w, frame h, square side) in cm
def view_cm(h_cm, w_px, h_px):
    diag = 2 * h_cm * math.tan(math.radians(DFOV / 2))
    k = diag / math.hypot(w_px, h_px)
    return w_px * k, h_px * k, min(w_px, h_px) * k * config.CROP_SCALE


def to_pil(img, size, nearest=False):
    img = cv2.resize(img, (size, size), interpolation=cv2.INTER_NEAREST if nearest else cv2.INTER_AREA)
    return Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))


def build_sheet(rows, path):
    label_w, gap, head = 250, 16, 60
    sheet = Image.new("RGB", (label_w + 2 * TILE + 3 * gap, head + len(rows) * (TILE + gap) + gap), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    d.text((label_w + gap, 18), "Camera: the middle square", font=font(22, True), fill=(0, 0, 0))
    d.text((label_w + 2 * gap + TILE, 18), f"What the model sees ({config.IMGSZ} px)", font=font(22, True), fill=(0, 0, 0))
    for i, r in enumerate(rows):
        y = head + i * (TILE + gap)
        d.text((gap, y + 6), f"{r['h']:g} cm", font=font(44, True), fill=(0, 0, 0))
        d.text((gap, y + 70), f"square {r['square']:.1f} cm", font=font(20), fill=(70, 70, 70))
        d.text((gap, y + 98), f"{r['mm_px']:.2f} mm per", font=font(20), fill=(70, 70, 70))
        d.text((gap, y + 124), "model pixel", font=font(20), fill=(70, 70, 70))
        sheet.paste(to_pil(r["square_img"], TILE), (label_w + gap, y))
        sheet.paste(to_pil(r["model_img"], TILE, nearest=True), (label_w + 2 * gap + TILE, y))
    sheet.save(path, quality=92)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sim", help="fake camera from a folder of photos")
    args = ap.parse_args()

    out = config.HERE / "heights"
    out.mkdir(exist_ok=True)
    cam = Camera(sim=args.sim, settings=False)
    print("\nPoint the camera straight down at the chart's center cross.")
    print("At each height: measure chart to lens, type the cm and press Enter. q = done.\n")
    rows = {}
    try:
        while True:
            try:
                s = input("height in cm (q = done): ").strip().lower()
            except EOFError:
                break
            if s in ("q", "quit", "done"):
                break
            try:
                h = float(s)
            except ValueError:
                print("  type a number like 25, or q")
                continue
            cam.skip(20)
            frame = cam.read()
            fh, fw = frame.shape[:2]
            square_img = crop(frame, size=int(min(fh, fw) * config.CROP_SCALE))
            photo = crop(frame)
            model_img = cv2.resize(photo, (config.IMGSZ, config.IMGSZ), interpolation=cv2.INTER_AREA)
            vw, vh, sq = view_cm(h, fw, fh)
            mm_px = sq * 10 / config.IMGSZ
            cv2.imwrite(str(out / f"h{h:g}_frame.jpg"), frame)
            cv2.imwrite(str(out / f"h{h:g}_model.png"), model_img)
            rows[h] = {"h": h, "square": sq, "mm_px": mm_px, "square_img": square_img, "model_img": model_img}
            print(f"  {h:g} cm: camera sees about {vw:.0f} x {vh:.0f} cm, the model's square is {sq:.1f} cm, "
                  f"{mm_px:.2f} mm per model pixel")
    except KeyboardInterrupt:
        pass
    finally:
        cam.close()
    if not rows:
        return
    ordered = [rows[h] for h in sorted(rows)]
    build_sheet(ordered, out / "sheet.jpg")
    print("\nheight  square   mm per model pixel")
    for r in ordered:
        print(f"{r['h']:5g}   {r['square']:5.1f} cm   {r['mm_px']:.2f}")
    print(f"\nsaved {out.relative_to(config.HERE)}/sheet.jpg. Copy it to your Mac:")
    print("  scp pi@<your-pi>:~/whichbin/heights/sheet.jpg ~/Desktop/")


if __name__ == "__main__":
    main()
