"""Does 5R1 open exchanges, wherever the whale is? Usage: opener.py S19A.csv S06_DIR S06_NEW_DIR

An exchange is a run of listed calls of any whale without a silence of 60 s, 4 calls or more. Its place is what the wearer does at the first
call. Rival to be tested: five regular clicks open an exchange (Weilgart and Whitehead 1993), and exchanges happen to begin on the way down.
"""
import collections
import csv
import glob
import re
import sys

import numpy as np
import scipy.io

calls = collections.defaultdict(list)
with open(sys.argv[1]) as f:
    r = csv.reader(f)
    next(r)
    for x in r:
        if x[4] in ("1.0", "0.0") and not (x[0][2:] == "106a" and float(x[1]) > 30625):  # the tag came off there
            calls[x[0][2:].lstrip("0")].append((float(x[1]), x[3], x[4] == "1.0"))
out = []
for f in sorted(glob.glob(sys.argv[2] + "/sw*prh*.mat") + glob.glob(sys.argv[3] + "/sw*prh*.mat")):
    t = re.search(r"sw\d\d_(\d+[a-z])", f)[1].lstrip("0")
    if t not in calls:
        continue
    m = scipy.io.loadmat(f, variable_names=["p", "fs"])
    fs, z = float(m["fs"].squeeze()), np.nan_to_num(m["p"].ravel())
    at = lambda s: z[min(len(z) - 1, max(0, int(s * fs)))]
    way = lambda s: "above 30 m" if at(s) < 30 else "down" if at(s + 10) - at(s - 10) > 10 else "up" if at(s + 10) - at(s - 10) < -10 else "level"
    c = sorted(calls[t])
    cut = [0, *(np.flatnonzero(np.diff([x[0] for x in c]) > 60) + 1), len(c)]
    for a, b in zip(cut, cut[1:]):
        if b - a >= 4:
            out.append((t, way(c[a][0]), [(k, own, way(s)) for s, k, own in c[a:b]]))
for w in ("above 30 m", "down", "up", "level"):
    v = [e for _, u, e in out if u == w]
    if v:
        first, rest = [e[0][0] == "5R1" for e in v], [k == "5R1" for e in v for k, *_ in e[1:]]
        any5 = [any(k == "5R1" for k, *_ in e) for e in v]
        print(f"exchanges that begin with the wearer {w}: {len(v)}; 5R1 is the first call in {sum(first)}, makes {100 * np.mean(rest):.0f}% of the {len(rest)} later calls, occurs at all in {sum(any5)}; commonest first calls " + ", ".join(f"{k} {n}" for k, n in collections.Counter(e[0][0] for e in v).most_common(4)))
# within exchanges with 5R1 on the way down: where in the exchange does it stand?
v = [e for _, u, e in out if u == "down" and any(k == "5R1" for k, *_ in e)]
rng = np.random.default_rng(1)
place = [np.mean([i / (len(e) - 1) for i, (k, *_) in enumerate(e) if k == "5R1"]) for e in v]
null = np.array([[np.mean(rng.choice(len(e), sum(k == "5R1" for k, *_ in e), replace=False)) / (len(e) - 1) for e in v] for _ in range(10000)]).mean(1)
print(f"within {len(v)} such exchanges on the way down, mean place of 5R1 (0 first, 1 last) {np.mean(place):.2f}, dealt anew {null.mean():.2f}, two-sided p {np.mean(np.abs(null - null.mean()) >= abs(np.mean(place) - null.mean())):.3f}")
# an exchange that goes on from the surface into the dive: do the types change with the way?
n = collections.Counter()
for _, u, e in out:
    if len({x[2] for x in e}) > 1:
        for k, own, w in e:
            n[w, k == "5R1"] += 1
print("exchanges in which the wearer changes its way, share of 5R1: " + ", ".join(f"{w} {n[w, True]} of {n[w, True] + n[w, False]}" for w in ("above 30 m", "down", "up", "level")))
