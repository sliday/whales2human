"""Checks thought of after the score. python3 -I after.py RELEASE_FOLDER"""
import os
import runpy
import sys
from collections import defaultdict

import numpy as np

g = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "last_tactic.py"))
analyse, line, arrays, typed = g["analyse"], g["line"], g["arrays"], g["typed"]
rows = g["load"](sys.argv[1])

dives = defaultdict(list)
for r in rows:
    dives[r["dep"], r["dive"]].append(r)
for d in dives.values():
    for k, r in enumerate(d):
        r["left"] = len(d) - 1 - k
        before = d[k - 1] if k else None
        r["past"] = [k > 0, *([before["type"] == "B", before["type"] == "A", before["x"][4], before["post"][0]] if before else [0, 0, 0, 0]),
                     r["x"][1] - before["x"][1] if before else 0]


def richer(q):
    """squares, cubes and products of the state, and the buzz before"""
    x = np.array([r["x"] for r in q], float)
    z = (x[:, :5] - x[:, :5].mean(0)) / x[:, :5].std(0)
    pairs = [z[:, i] * z[:, j] for i in range(5) for j in range(i, 5) if (i, j) != (4, 4)]
    return np.c_[x, np.array(pairs).T, z ** 3, np.array([r["past"] for r in q], float)]


t = typed(rows)
unit, last, y, x = arrays(t)
line("richer state, with the buzz before", analyse(unit, last, y, richer(t)))
unit, last, y, x = arrays([r for r in t if not r["x"][6]])
line("only buzzes with the whale already rising", analyse(unit, last, y, x[:, :6]))

print("\nthe same score for earlier buzzes, later ones removed")
for left in range(5):
    q = [dict(r, last=r["left"] == left) for r in t if r["left"] >= left]
    line(f"{left} buzzes before the last" if left else "the last", analyse(*arrays(q)))

print("\nramp-up and speed apart, every complete buzz")
full = [r for r in rows if np.isfinite(r["ramp"]) and np.isfinite(r["speed"])]
ramp, speed = (np.array([r[k] for r in full]) for k in ("ramp", "speed"))
for name, own, other in (("ramp-up", ramp, speed), ("speed", speed, ramp)):
    unit, last, y, x = arrays(full, y=own > np.median(own))
    line(f"{name}, the other one known too", analyse(unit, last, y, np.c_[x, np.log(other)]))
    line(f"{name}, state after the buzz known too", analyse(*arrays(full, post=True, y=y)))

print("\nlast typed buzz against the typed buzz just before it, same dive")
both = [(d[-2], d[-1]) for d in dives.values() if len(d) > 1 and d[-1]["type"] in "AB" and d[-2]["type"] in "AB"]
up = sum(a["type"] == "A" and b["type"] == "B" for a, b in both)
down = sum(a["type"] == "B" and b["type"] == "A" for a, b in both)
print(f"pairs {len(both)}: A then B {up}, B then A {down}, same {len(both) - up - down}")

print("\nProject CETI 2024 tags, ramp-up only, known before the buzz: tag and order in the dive")
import csv
import hashlib
name = os.path.join(sys.argv[1], "data/ceti2024/buzz_features.csv")
assert hashlib.sha256(open(name, "rb").read()).hexdigest() == "1092f1b5675224e77d856a7d792e79bb1123b18736805dc034972a4c23945d27"
ceti = [r for r in csv.DictReader(open(name))]
top = defaultdict(int)
for r in ceti:
    r["k"] = int(float(r["buzz_order_in_dive"]))
    top[r["unit_id"], r["dive_id"]] = max(top[r["unit_id"], r["dive_id"]], r["k"])
ceti = [r for r in ceti if r["ramp_up_duration_s"] not in ("", "nan", "NaN")]
ramp = np.array([float(r["ramp_up_duration_s"]) for r in ceti])
tag = np.array([r["unit_id"] for r in ceti])
last = np.array([r["k"] == top[r["unit_id"], r["dive_id"]] for r in ceti])
k = np.log([[r["k"]] for r in ceti])
dominica = np.median([r["ramp"] for r in full])
print(f"buzzes {len(ceti)}, dives {len(top)}, last buzzes with a ramp-up {last.sum()}, median ramp-up {np.median(ramp):.2f} s (2014-18: {dominica:.2f} s)")
line("ramp-up above the 2024 median", analyse(tag, last, ramp > np.median(ramp), k))
