"""The first two votes counted again from whales.csv by a program that shares no code with ahead.py and whales.py.

    python3 recount.py"""
import csv
import math
from collections import defaultdict
from datetime import datetime

import numpy as np

FIRST = {"ble384", "ble705"}
for test in (False, True):
    rows = [q for q in csv.DictReader(open("whales.csv")) if (q["deployment"] not in FIRST) == test]
    for q in rows:
        r, a, s = float(q["range"]), math.radians(float(q["bearing"])), datetime.fromisoformat(q["file"]).timestamp()
        q.update(r=r / 1e3, a=a, at=complex(r * math.cos(a), r * math.sin(a)), z=float(q["depth"]), t0=s + float(q["first"]), t1=s + float(q["last"]))
    for site in {q["deployment"][:3] for q in rows}:
        g = [q for q in rows if q["deployment"][:3] == site]
        names = sorted({q["deployment"] for q in g})
        X = np.array([[float(q["deployment"] == n) for n in names] + [q["r"], q["r"] ** 2, math.sin(q["a"]), math.cos(q["a"])] for q in g])
        z = np.array([q["z"] for q in g])
        z = z - X @ (np.linalg.pinv(X) @ z)
        for q, v in zip(g, z / math.sqrt((z ** 2).mean() - z.mean() ** 2)):
            q["d"] = v
    by = defaultdict(list)
    for q in rows:
        by[q["deployment"]].append(q)
    for heavy in ((True, False) if test else (True,)):
        top = bottom = 0.0
        pairs = later = 0
        for g in by.values():
            for q in g:
                if not heavy and q["deployment"] + q["file"][:8] in ("ble50820180910", "ble50820180911"):
                    continue
                before = [p["d"] for p in g if 60 <= q["t0"] - p["t1"] < 2700 and abs(p["at"] - q["at"]) > 2.5 * (q["t0"] - p["t1"]) + 300]
                if before:
                    top += np.mean(before) * q["d"]
                    bottom += (np.mean(np.square(before)) + q["d"] ** 2) / 2
                    pairs, later = pairs + len(before), later + 1
        print(f"{'test' if test else 'first seasons'}{'' if heavy else ' without 10 and 11 September 2018'}: {top / bottom:+.3f}, {pairs} pairs, {later} later whales")
