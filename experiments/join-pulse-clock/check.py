"""Rebuild the T-737 event census directly. No model or imports from the scorer."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path
from statistics import median

root = Path(sys.argv[1])
here = Path(__file__).resolve().parents[1]
dt, band = D(".020"), D(".10")


def records(name, sha):
    path = root / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError(name)
    with path.open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


calendar = {}
for r in records("S01/DominicaCodas.csv",
                 "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"):
    day, month, year = map(int, r["Date"].replace("/", "-").split("-"))
    calendar[r["codaNUM2018"]] = f"{year:04}-{month:02}-{day:02}"

with (here / "behaviour-labels/deployments.csv").open(encoding="utf-8", newline="") as f:
    limits = {r["tag"].split("_")[1]: (D(r["on_whale_s"]), D(r["off_whale_s"]))
              for r in csv.DictReader(f)}


class Call:
    def __init__(self, raw):
        self.tag = raw["Tag"][2:]
        self.role = raw["Focal"].strip()
        self.start = D(raw["TsTo"])
        self.n = int(raw["nClicks"])
        self.gaps = [D(raw[f"ICI{i}"]) for i in range(1, min(41, self.n))]
        self.marks = [self.start]
        for v in self.gaps:
            if v <= 0:
                break
            self.marks.append(self.marks[-1] + v)
        self.last = self.marks[-1]
        self.complete = len(self.marks) == self.n <= 40
        vals = [D(raw[f"IPI{i}"].strip() or 0) for i in range(1, 41)]
        self.first = vals[:3]
        good = [v for v in vals if 0 < v < 20]
        self.value = median(good) if good else None


tags, dates = defaultdict(list), defaultdict(set)
for row in records("S19A/dswp-2014-2016-retagged-maor-2025.csv",
                   "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"):
    call = Call(row)
    tags[call.tag].append(call)
    if row["codaNUM2018"] in calendar:
        dates[call.tag].add(calendar[row["codaNUM2018"]])
assert all(len(dates[t]) == 1 for t in tags)
flagged = set()
previous = defaultdict(list)
for tag, calls in tags.items():
    for c in calls:
        group = previous[next(iter(dates[tag])), c.n]
        for x in group:
            if x.tag == tag or "1.0" not in (x.role, c.role):
                continue
            if all(abs(i-j) <= D(".002") for i, j in zip(x.gaps, c.gaps)):
                flagged.update([c, x])
        group.append(c)

counts = defaultdict(Counter)
for tag, calls in sorted(tags.items()):
    on, off = limits[tag]
    day = next(iter(dates[tag]))
    tally = counts[day]
    own = [c for c in sorted(calls, key=lambda r: r.start) if c.role == "1.0"]
    if not own:
        continue
    train = [c for c in own if c.complete and c not in flagged and c.value]
    ref = median([c.value for c in train]) if train else None
    other = [c for c in calls if c.role == "0.0"]
    blocked = [c.last for c in other if not c.complete]
    disputed = [c for c in calls if c in flagged]
    # Work backwards from actual next starts. There is no need to build
    # any censored risk members to verify this finite event count.
    for origin, event in zip(own, own[1:]):
        a, b = origin.last, event.start
        if not origin.complete or not 0 < b-a <= 60:
            continue
        if any(c.start <= b and c.last >= a-60 for c in disputed):
            continue
        if any(x < b and a < x+7 for x in blocked):
            continue
        through = a
        for c in sorted(calls, key=lambda r: r.start):
            if c.start > through+30 or c.start >= b:
                break
            through = max(through, c.last)
        if b > through+30:
            continue
        tally["events"] += 1
        cues = [c for c in other if b-1 < c.start <= b]
        tally["any"] += bool(cues)
        original = [c for c in cues if c.value and ref and abs(c.value-ref) > band]
        if not original:
            continue
        tally["old"] += 1
        tally["upper"] += any(len(c.marks) >= 3 and c.marks[2] < b for c in original)
        if a-60 < on or b >= off:
            continue
        for k in [1, 2, 3]:
            for c in original:
                if len(c.marks) < k or c.marks[k-1] >= b-dt:
                    continue
                if not all(0 < v < 20 for v in c.first[:k]):
                    continue
                past = [x.value for x in train if x.start >= on and x.last <= c.start-dt]
                if len(past) >= 3 and abs(median(c.first[:k])-median(past)) > band:
                    tally[f"k{k}"] += 1
                    break

keys = "events any old upper k1 k2 k3".split()
print("flags", len(flagged))
print("date", *keys)
for day, stats in sorted(counts.items()) + [("ALL", sum(counts.values(), Counter()))]:
    print(day, *(stats[key] for key in keys))
