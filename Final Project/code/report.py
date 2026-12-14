"""Summarize live scans for the user-test write-up.

python report.py               today's scans
python report.py --tag P1      one participant (scans saved with whichbin.py --tag P1)
python report.py --all         every day

Prints a Markdown summary and saves it to data/scans/report.md.
"""
import argparse
import json
import statistics
import time
from collections import Counter, defaultdict

import config


def load(day, tag):
    path = config.SCANS_DIR / "scans.jsonl"
    if not path.exists():
        raise SystemExit(f"no scans yet: {path} is missing (run whichbin.py first)")
    rows = []
    for line in path.read_text().splitlines():
        try:
            r = json.loads(line)
        except json.JSONDecodeError:
            continue
        if day and not r.get("time", "").startswith(day):
            continue
        if tag and r.get("tag") != tag:
            continue
        rows.append(r)
    return rows


def median(xs):
    xs = [x for x in xs if x is not None]
    return f"{statistics.median(xs):.1f} s" if xs else "-"


def summarize(rows):
    out = ["| Tag | Scans | Asked | Yes | No | No answer | Unsure, said Trash | Median answer time | Median scan to result |",
           "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    groups = defaultdict(list)
    for r in rows:
        groups[r.get("tag") or "untagged"].append(r)
    for tag, rs in sorted(groups.items()):
        asked = [r for r in rs if r.get("question")]
        out.append(f"| {tag} | {len(rs)} | {len(asked)} | {sum(r.get('answer') is True for r in asked)} | "
                   f"{sum(r.get('answer') is False for r in asked)} | {sum(r.get('answer') is None for r in asked)} | "
                   f"{sum(bool(r.get('doubt')) for r in rs)} | {median([r.get('answer_s') for r in asked])} | "
                   f"{median([r.get('seconds') for r in rs])} |")
    bins = Counter(r.get("bin") for r in rows)
    out += ["", "Bins given: " + ", ".join(f"{config.BINS.get(b, (b,))[0]} {n}" for b, n in bins.most_common())]
    out += ["", "| Time | Tag | Model's guess | Question | Answer | Final bin |", "| --- | --- | --- | --- | --- | --- |"]
    for r in rows:
        ans = {True: "yes", False: "no", None: "-"}[r.get("answer")]
        if r.get("question") and r.get("answered_by"):
            ans += f" ({r['answered_by']}" + (f", {r['answer_s']} s)" if r.get("answer_s") is not None else ")")
        final = config.BINS.get(r.get("bin"), (r.get("bin"),))[0] + (" (unsure)" if r.get("doubt") else "")
        guess = f"{r.get('guess_class')} {r.get('bin_conf', 0) * 100:.0f}%"
        out.append(f"| {r.get('time', '')[11:]} | {r.get('tag') or ''} | {guess} | {r.get('question') or ''} | {ans} | {final} |")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tag")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--day", help="YYYY-MM-DD (default today)")
    args = ap.parse_args()
    day = None if args.all else (args.day or time.strftime("%Y-%m-%d"))
    rows = load(day, args.tag)
    if not rows:
        raise SystemExit("no matching scans")
    text = summarize(rows)
    (config.SCANS_DIR / "report.md").write_text(text + "\n")
    print(text)
    print(f"\nsaved {config.SCANS_DIR / 'report.md'}")


if __name__ == "__main__":
    main()
