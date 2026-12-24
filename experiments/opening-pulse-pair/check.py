"""Recount from consecutive wearer rows, adapting #2616's Decimal reader. No scorer imports."""
import csv
import hashlib
import sys
from collections import defaultdict
from decimal import Decimal as D, getcontext
from pathlib import Path
from statistics import mean, median

getcontext().prec = 54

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

deploy = here / "behaviour-labels/deployments.csv"
if hashlib.sha256(deploy.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != (
        "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"):
    raise ValueError("Changed attachment bounds")
with deploy.open(encoding="utf-8", newline="") as f:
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
        self.first = vals[0]
        good = [v for v in vals if 0 < v < 20]
        self.value = median(good) if good else None


tags, dates = defaultdict(list), defaultdict(set)
calls = records("S19A/dswp-2014-2016-retagged-maor-2025.csv",
                "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
for line, row in enumerate(calls, 2):
    call = Call(row)
    call.line = line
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


def score(delta):
    return 1 + int(delta > 0) - int(delta < 0)


def label(cue, event, origin, train, limits):
    if len(cue) != 1:
        return "multiple", None
    a, b = cue[0], event
    on, off = limits
    if origin.last < on+60 or b.start >= off-dt:
        return "attachment", None
    if b.start-a.start <= dt:
        return "late", None
    past = [c.value for c in train if c.start >= on and c.last <= a.start-dt]
    if len(past) < 3:
        return "history", None
    if not 0 < a.first < 20:
        return "missing_A", None
    if not 0 < b.first < 20:
        return "missing_B", None
    return "scored", median(past)


donors, ledger, pairs = defaultdict(list), {}, {}
events = 0
for tag, calls in sorted(tags.items()):
    on, off = limits[tag]
    day = next(iter(dates[tag]))
    own = [c for c in sorted(calls, key=lambda r: r.start) if c.role == "1.0"]
    if not own:
        continue
    train = [c for c in own if c.complete and c not in flagged and c.value]
    vals = [c.value for c in train if c.start >= on and c.last < off-dt]
    if len(vals) >= 3:
        donors[day].append(median(vals))
    times = [t for c in calls for t in c.marks]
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
        events += 1
        cue = [c for c in other if 0 <= b-c.start < 1]
        if not cue:
            continue
        reason, ref = label(cue, event, origin, train, limits[tag])
        ids = ",".join(str(c.line) for c in cue)
        ledger[event.line] = [day, "sw"+tag, ids, event.line, reason]
        if ref is None:
            continue
        x, y = cue[0].first, event.first
        clean = all(sum(abs(t-mark) <= D(".01") for t in times) == 1
                    for mark in (cue[0].start, event.start))
        mask = int(ref-band <= x <= ref+band) + 2*int(ref-band <= y <= ref+band)
        proximity = ("neither", "A", "B", "both")[mask]
        pairs[event.line] = (day, ref, x, y, int(clean), proximity)

assert (len(flagged), events, len(ledger)) == (457, 959, 262)
print("flags starts cued scored", len(flagged), events, len(ledger), len(pairs))
for drop in [None] + sorted(set.union(*dates.values())):
    by_day = defaultdict(list)
    for i, (day, ref, x, y, isolated, proximity) in pairs.items():
        if day == drop:
            continue
        generic = median([median(v) for d, v in donors.items() if d not in (day, drop)])
        # Compare squared distances by the sign of their factored difference.
        scores = [score((y-x)*(2*r-x-y)) for r in (ref, generic)] + [score(y-x)]
        if drop is None:
            ledger[i].extend([*scores, isolated, proximity])
        by_day[day].append(scores)
    daily = [[D(sum(col))/(2*len(rows)) for col in zip(*rows)] for rows in by_day.values()]
    own, other, large = map(mean, zip(*daily))
    print(drop or "all", *(f"{z:.6f}" for z in (own, other, large, own-max(D(".5"), other, large))))
lines = [" ".join(map(str, ledger[i])) for i in sorted(ledger)]
print("case ledger", hashlib.sha256("\n".join(lines).encode()).hexdigest())

# Post hoc fixed-reference ceiling. Sweep from left to right, changing the
# score only when the reference crosses a midpoint. A tie gives the average
# of adjacent scores so cannot improve the maximum.
sizes = defaultdict(int)
for day, *_ in pairs.values():
    sizes[day] += 1
current, changes = D(0), defaultdict(D)
for day, _, x, y, *_ in pairs.values():
    weight = D(1)/(len(sizes)*sizes[day])
    current += weight*score(x-y)/2
    changes[x+y] += weight*(score(y-x)-1)
best = current
for key in sorted(changes):
    current += changes[key]
    best = max(best, current)
print("post hoc fixed ceiling", f"{best:.6f}")
