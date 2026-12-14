"""Fix a class where you forgot to press n: split its photos back into separate objects.

python regroup.py food 6                    split at the 5 longest pauses between photos (6 objects)
python regroup.py food --starts 1 9 17 25   or say which photo starts each object (numbers from the preview)

It shows the groups first and only renames after you type y.
"""
import argparse
import re

import config

NAME = re.compile(r"^o(\d+)_s(\d+)_(\d{6})(\d{3})\.jpg$")


def taken_at(m):
    t = m.group(3)
    return int(t[:2]) * 3600 + int(t[2:4]) * 60 + int(t[4:6]) + int(m.group(4)) / 1000


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cls", help="class folder, e.g. food")
    ap.add_argument("objects", type=int, nargs="?", help="how many different objects you photographed")
    ap.add_argument("--starts", type=int, nargs="+", help="photo numbers (as in the preview) where each object begins")
    ap.add_argument("--yes", action="store_true", help="rename without asking")
    args = ap.parse_args()

    folder = config.RAW_DIR / args.cls
    photos = []
    for p in folder.glob("*.jpg"):
        m = NAME.match(p.name)
        if m:
            photos.append((taken_at(m), p))
    photos.sort()
    if not photos:
        raise SystemExit(f"no photos in {folder}")

    # cut points: positions (0-based) where a new object begins
    if args.starts:
        cuts = sorted({s - 1 for s in args.starts if 1 < s <= len(photos)})
    elif args.objects:
        if args.objects > len(photos):
            raise SystemExit(f"only {len(photos)} photos, fewer than {args.objects} objects")
        gaps = sorted(range(1, len(photos)), key=lambda i: photos[i][0] - photos[i - 1][0], reverse=True)
        cuts = sorted(gaps[:args.objects - 1])
    else:
        raise SystemExit("say how many objects (python regroup.py food 6) or use --starts")

    groups, begin = [], 0
    for c in cuts + [len(photos)]:
        groups.append(photos[begin:c])
        begin = c

    print(f"{args.cls}: {len(photos)} photos -> {len(groups)} objects (photo numbers in the order taken)")
    pos = 1
    for k, g in enumerate(groups, 1):
        pause = g[0][0] - photos[pos - 2][0] if pos > 1 else 0
        note = f", {pause:.0f} s pause before" if pos > 1 else ""
        print(f"  object {k}: photos {pos}-{pos + len(g) - 1} ({len(g)} photos{note})")
        pos += len(g)
    if not args.yes and input("Rename them like this? (y/n) ").strip().lower() != "y":
        print("nothing changed")
        return

    # rename in two passes so new names never collide with old ones
    moves = []
    for k, g in enumerate(groups, 1):
        for j, (_, p) in enumerate(g, 1):
            stamp = p.name.split("_", 2)[2]
            tmp = p.with_name(f"tmp_{p.name}")
            p.rename(tmp)
            moves.append((tmp, folder / f"o{k:02d}_s{j:02d}_{stamp}"))
    for tmp, final in moves:
        tmp.rename(final)
    print(f"done: {args.cls} now has {len(groups)} objects. Check with: python split.py")


if __name__ == "__main__":
    main()
