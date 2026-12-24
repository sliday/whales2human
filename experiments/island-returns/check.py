"""Recount using integer microseconds, exact absolute errors and an offset index."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import accumulate
from pathlib import Path
from statistics import mean


def micros(s, scale):
    value = Q(s) * scale
    if value.denominator != 1:
        raise ValueError("Unsupported precision")
    return int(value)


def copied(a, b):
    # Each later click supports any offset within 1500 us of a difference.
    offsets = defaultdict(set)
    for index, t in enumerate(b):
        for s in a:
            offsets[t-s].add(index)
    keys = sorted(offsets)
    for base in keys:
        covered = set()
        for other in keys:
            if other > base+1500:
                break
            if other >= base-1500:
                covered.update(offsets[other])
        if len(covered) >= 3 and 4*len(covered) >= 3*min(len(a), len(b)):
            return True
    return False


def returns(rows, d, starts, t, a, x, y):
    # First later candidate in the union of the two broad direction bands.
    for row in rows:
        if not t < starts[row] <= t + 5000000:
            continue
        if min(abs(d[row]-x), abs(d[row]-y)) >= 1000:
            continue
        if (max(abs(d[row]-x), abs(d[row]-y)) <= 150 and abs(d[row]-a) >= 1000
                and sum(starts[k] == starts[row] for k in rows) == 1):
            return row
        break
    return None


path = Path(sys.argv[1])
if hashlib.sha256(path.read_bytes()).hexdigest() != (
    "df9bb3ad9c0a4fda1c6528d88d6a89baadc62f6a77d3046cb6ea66c2b540ac7e"
):
    raise SystemExit("Wrong input")
arrivals, clock, bearing, irregular = {}, {}, {}, {}
blocks = defaultdict(list)
with path.open(newline="") as fh:
    for i, r in enumerate(csv.DictReader(fh), 2):
        blocks[r["encounter"]].append(i)
        clock[i] = micros(r["start"], 1000000)
        bearing[i] = micros(r["delay_ms"], 1000)
        gaps = [micros(g, 1000) for g in r["gaps_ms"].split()]
        assert len(gaps)+1 == int(r["clicks"]) and len(gaps) >= 2 and min(gaps) > 0
        arrivals[i] = list(accumulate([clock[i]] + gaps))
        irregular[i] = Q(abs(gaps[0]-gaps[1]), gaps[0]+gaps[1])

copies = set()
for ids in blocks.values():
    ids.sort(key=lambda k: (clock[k], k))
    for i, later in enumerate(ids):
        for earlier in reversed(ids[:i]):
            if clock[later]-clock[earlier] > 8000000:
                break
            if abs(bearing[earlier]-bearing[later]) >= 1000 and copied(arrivals[earlier], arrivals[later]):
                copies.add(later)
                break
print("Echo flags", sorted(copies))

for remove in (True, False):
    counts = Counter()
    stable = []
    losses = defaultdict(list)
    for day, all_ids in blocks.items():
        ids = [i for i in all_ids if not remove or i not in copies]
        duplicates = Counter(clock[i] for i in ids)
        for x, y, z in zip(ids, ids[1:], ids[2:]):
            if max(duplicates[clock[i]] for i in (x, y, z)) > 1:
                continue
            if not arrivals[x][2] < clock[y] <= clock[x]+10000000:
                continue
            if not arrivals[y][2] < clock[z] <= clock[y]+10000000:
                continue
            t = arrivals[z][2]
            if any(clock[z] < clock[j] <= t for j in ids):
                continue
            bx, by, a = bearing[x], bearing[y], bearing[z]
            if abs(bx-by) > 150 or min(abs(bx-a), abs(by-a)) < 1000:
                continue
            counts["issued"] += 1
            targets = [returns(ids, bearing, clock, t, a-d, bx-d, by-d) for d in (0, -120, 120)]
            target = targets[0]
            if not target:
                continue
            counts["returns"] += 1
            if len(set(targets)) == 1:
                stable.append(target)
            u, v, w, goal = [irregular[i] for i in (x, y, z, target)]
            predictions = (4*u+4*v, 3*u+3*v+2*w, 3*u+5*v)
            losses[day].append([abs(p/8-goal) for p in predictions])
    daily = [list(map(mean, zip(*items))) for items in losses.values()]
    score = tuple(round(float(mean(v)), 9) for v in zip(*daily))
    print("filtered", remove, counts, "dates", len(daily), "errors", score, "stable rows", stable)
    if remove:
        assert len(copies) == 6 and counts == {"issued": 20, "returns": 6}
        assert len(daily) == 3 and stable == [138]
        assert score == (0.109408534, 0.127078253, 0.127623268)
    else:
        assert counts == {"issued": 21, "returns": 7}
        assert len(daily) == 4 and score == (0.112322978, 0.145267796, 0.145463335)
