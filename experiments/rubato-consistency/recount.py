"""Direct CSV recount of the .25 contrast. No imports from the scorer."""
import csv
import hashlib
import math
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

path = Path(sys.argv[1])
if hashlib.sha256(path.read_bytes()).hexdigest() != "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2":
    raise ValueError("Unexpected S01 input")
batches = defaultdict(list)
logdur, gaps = {}, {}
with path.open() as fh:
    for i, r in enumerate(csv.DictReader(fh), 2):
        rec = r["REC"]
        n, d, start = int(r["nClicks"]), float(r["Duration"]), float(r["TsTo"])
        if rec[2:5] not in "106 114 119 061 078 085 090".split() or n < 3 or d <= 0:
            continue
        batches[rec].append((start, i, r["Whale"], n, start + d))
        logdur[i] = math.log(d)
        gaps[i] = [float(r[f"ICI{j}"]) for j in range(1, n)]

history, links = defaultdict(list), {}
for rec, seq in sorted(batches.items()):
    seq.sort()
    day = rec[:5]
    for start, i, b, n, end in seq:
        prev = next((p for p in reversed(seq) if p[2:4] == (b, n) and start-60 <= p[0] < start), None)
        if not prev:
            continue
        cues = (h for h in seq if h[3] == n and h[2] != b and prev[0] < h[0]
                and start-10 <= h[4] <= start)
        cue = min(cues, key=lambda h: (-h[4], h[0], h[1]), default=None)
        if not cue:
            continue
        mirror = next((f for f in seq if f[2:4] == cue[2:4] and end < f[0] <= end+10), None)
        if not mirror:
            continue
        if any(other != rec and len(gaps[j]) == n-1 and
               max(map(lambda x, y: abs(x-y), gaps[j], gaps[i])) < .002 for other, j in history[day]):
            continue
        history[day].append((rec, i))
        links[i] = prev[1], cue[1], mirror[1]


def trace(i):
    total, weight = 0., 1.
    while i in links:
        total += .75 * weight * logdur[i]
        weight /= 4
        i = links[i][1]
    return total + weight * logdur[i]


def cross(x, y):
    a, b = mean(x), mean(y)
    return math.fsum((i-a)*(j-b) for i, j in zip(x, y))


print(len(links), {d: len(v) for d, v in history.items()})
for mode in ("observed", "target-only", "consistent"):
    get = trace if mode == "consistent" else logdur.__getitem__
    x, z, y = [], [], []
    for t, (p, h, f) in links.items():
        x.append(get(h) - get(p))
        z.append(get(f) - get(p))
        target = .75 * logdur[t] + .25 * logdur[h] if mode == "target-only" else get(t)
        y.append(target - get(p))
    xx, zz, xz = cross(x, x), cross(z, z), cross(x, z)
    contrast = ((zz+xz)*cross(x, y) - (xx+xz)*cross(z, y)) / (xx*zz - xz*xz)
    print(mode, f"{contrast:+.9f}")
print("Example T P H F where H is also a target",
      next((t, p, h, f, "H copied", links[h][1]) for t, (p, h, f) in links.items() if h in links))
