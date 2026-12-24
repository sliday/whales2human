"""The planned difference counted again from whales.csv by a program that shares no code with distance.py.

    python3 recount.py"""
import csv
import itertools
import math

import numpy as np

TEST = {"ble508", "ble501", "sav505", "sav509", "sav510", "sav679", "wil379", "wil504", "wil511", "wil532"}
for season in (False, True):
    rows = [q for q in csv.DictReader(open("whales.csv")) if (q["deployment"] in TEST) == season]
    for q in rows:
        r, a = float(q["range"]), math.radians(float(q["bearing"]))
        q.update(r=r, a=a, x=r * math.cos(a), y=r * math.sin(a), z=float(q["depth"]), s=float(q["first"]), e=float(q["last"]), site=q["deployment"][:3])
    for site in sorted({q["site"] for q in rows}):
        g = [q for q in rows if q["site"] == site]
        names = sorted({q["deployment"] for q in g})
        A = np.array([[1.0 * (q["deployment"] == n) for n in names] + [q["r"] / 1e3, (q["r"] / 1e3) ** 2, math.cos(q["a"]), math.sin(q["a"])] for q in g])
        z = np.array([q["z"] for q in g])
        left = z - A @ (np.linalg.pinv(A) @ z)
        for q, v in zip(g, left / left.std()):
            q["d"] = v
    sums = {"near": [0, 0, 0], "far": [0, 0, 0]}
    key = lambda q: (q["deployment"], q["file"])
    for _, g in itertools.groupby(sorted(rows, key=key), key=key):
        pairs = [(p, q) for p, q in itertools.combinations(list(g), 2)
                 if min(p["e"], q["e"]) - max(p["s"], q["s"]) >= 30 and math.acos(max(-1, min(1, math.cos(p["a"] - q["a"])))) >= math.radians(15) - 1e-9]
        if pairs:
            w = len({id(e) for p in pairs for e in p}) / len(pairs)
            for p, q in pairs:
                far = math.dist((p["x"], p["y"]), (q["x"], q["y"]))
                for name, inside in (("near", far < 2000), ("far", far >= 3000)):
                    if inside:
                        s = sums[name]
                        s[0] += w * p["d"] * q["d"]
                        s[1] += w * (p["d"] ** 2 + q["d"] ** 2) / 2
                        s[2] += 1
    n, f = (sums[k][0] / sums[k][1] for k in ("near", "far"))
    print(f"{'test' if season else 'development'}: near {n:+.3f} ({sums['near'][2]} pairs), far {f:+.3f} ({sums['far'][2]} pairs), difference {n - f:+.3f}")
