"""Predictor-only inventory for the caller-dive plan: wearer codas by tag, depth and
vertical speed at the coda. Reads no outcome (nothing after the coda's end).

    python3 -I experiments/caller_dive_inventory.py RETAG.csv S06_DIR
"""
import csv
import hashlib
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter

RETAG_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
YEAR = {"106": 14, "114": 14, "119": 14, "103": 16, "115": 16, "133": 16, "134": 16}

retag, tagdir = sys.argv[1], Path(sys.argv[2])
assert hashlib.sha256(Path(retag).read_bytes()).hexdigest() == RETAG_SHA
rows = {}
with open(retag, newline="", encoding="utf-8-sig") as fh:
    for r in csv.DictReader(fh):
        if r["Focal"] not in ("", "nan", "NaN") and float(r["Focal"]) == 1:
            rows.setdefault(r["Tag"], []).append((float(r["TsTo"]), r["Date"]))
for tag in sorted(rows):
    f = sorted(tagdir.glob(f"sw{YEAR.get(tag[2:5], 15)}_{tag[2:]}prh*.mat"))
    if len(f) != 1:
        print(tag, "no prh")
        continue
    d = loadmat(f[0], squeeze_me=True, variable_names=["p", "fs"])
    fs = float(d["fs"])
    p = np.asarray(d["p"], float)
    good = np.isfinite(p)
    p = np.interp(np.arange(len(p)), np.flatnonzero(good), p[good])
    z = median_filter(p, 5, mode="nearest")
    c = Counter()
    for t, _ in rows[tag]:
        i = int(t * fs)
        i6, i1 = int((t - 6) * fs), int((t - 1) * fs)
        if i1 >= len(z) or i6 < 0:
            c["out"] += 1
            continue
        vz = (z[i1] - z[i6]) / 5
        band = "<10" if z[i] < 10 else "10-100" if z[i] < 100 else ">=100"
        mv = "desc" if vz >= 0.5 else "asc" if vz <= -0.5 else "level"
        c[(band, mv)] += 1
    print(tag, rows[tag][0][1], dict(sorted(c.items(), key=str)))
