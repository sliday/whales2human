"""T-834. Replay the bottom scores without audio or rebuild the compact case list."""
import argparse
import csv
import json
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from pathlib import Path
from statistics import fmean

TABLE = Path(__file__).with_name("path-profile.csv")
# Development sensitivity only. These two earlier pulses passed path_profile_witness.py.
EXTRA = {("2023-12-19--22-00-00.flac", 28286776), ("2023-12-21--22-00-00.flac", 2701790)}
SCORES = "profile level combined ref3 query3 within local third third_db same blank flag own loud base".split()
CHECKS = "past fresh strict ordered one clipped uneven hidden".split()
FIELDS = ["split", "file", "path_a", "path_b", "a1_a", "a1_b",
          *SCORES, *CHECKS, "repeated", "median", "status", "gap", "alternative"]


def read_trials(path, nfiles):
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    files = [line for line in lines if ".flac A2 -1s/+1s" in line]
    counts = {line.split()[0]: int(line.split(" issued ")[1].split()[0]) for line in files}
    rows = [json.loads(line[6:]) for line in lines if line.startswith("trial ")]
    if len(files) != nfiles or len(counts) != nfiles or Counter(counts) != Counter(r["file"] for r in rows):
        raise ValueError(f"Expected --details for {nfiles} complete files in {path}")
    return rows


def export(dev, reserve, target):
    cases = {"dev": read_trials(dev, 3), "reserve": read_trials(reserve, 19)}
    with target.open("w", encoding="utf-8", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(FIELDS)
        for name, rows in cases.items():
            for r in rows:
                writer.writerow([name, r["file"], *r["ids"], r["a"][0], r["t"],
                                 *(f"{r[k]:g}" for k in SCORES), *(int(r[k]) for k in CHECKS),
                                 sum(r["repeat"]),
                                 r["m"], r["status"], r["gap"] or "", r.get("alternative", "")])


def replay(rows, dev=False):
    y = Counter(r["status"] for r in rows)
    dates = defaultdict(list)
    for r in rows:
        dates[r["file"][:10]].append(r)
    matches, losses, counts = [], [], []
    gaps = ["gap", "alternative"]
    if dev:
        gaps.append("extra")
    print("pairs", len(rows), "returns", dict(y))
    for date, day in sorted(dates.items()):
        wins = [sum(float(r[k]) for r in day) for k in ("profile", "level", "combined")]
        matches.append([n/len(day) for n in wins])
        valid = [r for r in day if r["status"] == "ok"]
        counts.append((len(day), len(valid)))
        flags = [r for r in valid if int(r["flag"])]
        print(date, "pairs", len(day), "profile level combined", wins, "verified", len(valid),
              "breaks", sum(event(r) for r in valid), "flagged", len(flags),
              "breaks when flagged", sum(event(r) for r in flags))
        if valid:
            losses.append([fmean(loss(r, k, g) for r in valid)
                           for g in gaps for k in (None, "flag", "own", "loud")])
    if matches:
        print("dates with at least ten pairs / ten returns", [sum(n >= 10 for n in x) for x in zip(*counts)])
        print("match rates, equal dates", [round(fmean(x), 7) for x in zip(*matches)])
    if losses:
        metrics = [round(fmean(x), 7) for x in zip(*losses)]
        for i, key in enumerate(gaps):
            print(key, "Brier base A B dB, equal dates", metrics[4*i:4*i+4])
        rotations([r for r in rows if r["status"] == "ok"])


def rotations(rows):
    """Exact check of the simulated tail. Count shifts, including ties and zero."""
    dates = Counter(r["file"][:10] for r in rows)
    files = defaultdict(list)
    for r in rows:
        files[r["file"]].append(r)
    choices = []
    for file, group in files.items():
        # In hundredths of Brier loss, (b-y)^2 - (b+1-y)^2 for b,y in tenths.
        savings = [2*(10*event(r)-round(10*float(r["base"])))-1 for r in group]
        flags = [int(r["flag"]) for r in group]
        totals = [sum(v*flags[j-shift] for j, v in enumerate(savings)) for shift in range(len(group))]
        choices.append([Fraction(t, dates[file[:10]]) for t in totals])
    observed = sum(seq[0] for seq in choices)
    at_least = total = 0
    for shifted in product(*choices):
        total += 1
        at_least += sum(shifted) >= observed
    print("rotations at least as good as observed", at_least, "of", total)


def event(r, gap="gap"):
    if gap == "extra":
        gap = "alternative" if (r["file"], int(r["a1_b"])) in EXTRA else "gap"
    m = int(r["median"])
    return int(10*abs(int(r[gap])-m) > m)


def loss(r, cue, gap):
    bump = .1*int(r[cue]) if cue else 0
    return (float(r["base"])+bump-event(r, gap))**2


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--export", nargs=3, type=Path, metavar=("DEV", "RESERVE", "OUTPUT"))
    args = ap.parse_args()
    if args.export:
        export(*args.export)
    else:
        with TABLE.open(encoding="utf-8", newline="") as src:
            records = list(csv.DictReader(src))
        for panel in ("dev", "reserve"):
            print(panel)
            replay([r for r in records if r["split"] == panel], dev=panel == "dev")
