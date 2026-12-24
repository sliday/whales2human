"""How often does the table of a tag at the surface show a coda in two minutes in which a companion's table lists one?

cover.py S06 retag.csv          added in review; prints counts only

Clocks: codas with equal click counts and intervals within 2 ms give the offset of two tags (at least five must agree).
Windows: each stay at the surface is cut into two minutes from its end backwards, from the first to the last dive of the tag below 20 m.
"""
import csv
import re
import sys
from itertools import permutations
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.stats import binomtest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "listing-share"))
from listing import worn

SPAN = 120.0
codas, depth = {}, {}
with open(sys.argv[2], newline="", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        codas.setdefault(r["Tag"][2:], []).append((float(r["TsTo"]), int(float(r["nClicks"])), np.array([float(r[f"ICI{i}"] or 0) for i in range(1, 41)])))
for f in sorted(Path(sys.argv[1]).glob("sw*prh*.mat")):
    m = loadmat(f, variable_names=["p", "fs"])
    p, fs = m["p"].ravel().astype(float), float(m["fs"].squeeze())
    depth[re.match(r"sw\d\d_(\d+[a-z])prh", f.name)[1]] = p, fs, *worn(p, fs)


def offset(a, b):
    lag = np.array([x[0] - y[0] for x in codas[a] for y in codas[b] if x[1] == y[1] and np.abs(x[2] - y[2]).max() < .002])
    near = [(np.abs(lag - v) < .7).sum() for v in lag]
    return np.median(lag[np.abs(lag - lag[np.argmax(near)]) < .7]) if near and max(near) >= 5 else None


for top in (5.0, 2.0):
    pairs = {}
    for a, b in permutations(sorted(set(codas) & set(depth)), 2):
        shift = offset(a, b) if a[:-1] == b[:-1] else None
        if shift is None:
            continue
        p, fs, first, last = depth[a]
        mine, other = np.array([c[0] for c in codas[a]]), np.array([c[0] for c in codas[b]])
        other = other[(other >= depth[b][2]) & (other <= depth[b][3])] + shift
        up = np.r_[False, p < top, False]
        for i, j in zip(np.flatnonzero(up[1:] & ~up[:-1]) / fs, np.flatnonzero(~up[1:] & up[:-1]) / fs):
            start, end = max(i, first), min(j, last)
            while end - SPAN >= start:
                if ((other >= end - SPAN) & (other < end)).any():
                    k = pairs.setdefault(f"{a} beside {b}", [0, 0])
                    k[0] += ((mine >= end - SPAN) & (mine < end)).any()
                    k[1] += 1
                end -= SPAN
    k, n = (int(sum(v[i] for v in pairs.values())) for i in (0, 1))
    ci = binomtest(k, n).proportion_ci()
    print(f"tag above {top:g} m for two minutes, the companion's table lists a coda: {n} windows, the tag's own table shows any coda in {k} ({k / n:.0%}, 95% {ci.low:.0%} to {ci.high:.0%} if independent)")
    print("  " + ", ".join(f"{t}: {h} of {m}" for t, (h, m) in pairs.items()))
