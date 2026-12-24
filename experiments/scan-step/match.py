"""After both scores: like with like, no straight line through the tilt. Usage: match.py clall.txt S06_DIR S06_NEW_DIR

In #1908 a planned result on the same tags fell when windows of like tilt and depth were set side by side. So here too: every pair of windows
of one dive with the nose at the same tilt and at the same depth. Slope of the difference in turning on the difference in the gap.
"""
import glob
import importlib.util
import pathlib
import re
import sys

import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location("sideways", pathlib.Path(__file__).with_name("sideways.py"))
q = importlib.util.module_from_spec(spec)
spec.loader.exec_module(q)
s = q.s
rng = np.random.default_rng(6)
clicks = {k: np.sort(v.sss.values) for k, v in pd.read_csv(sys.argv[1], sep=" ").groupby("tag")}
D = {}
for f in sorted(glob.glob(sys.argv[2] + "/sw*prh*.mat") + glob.glob(sys.argv[3] + "/sw*prh*.mat")):
    t = re.search(r"(sw\d\d_\d+[a-z])", f)[1]
    if t in clicks and t != "sw16_133b" and (v := q.table(f, clicks[t], t in q.FAULTY)):
        D[t] = v
first = [t for t in D if t not in q.FAULTY]


def slope(w, y, tilt, near, depth):
    a = b = 0.
    n = 0
    for d in np.unique(w[:, 0]):
        k = np.flatnonzero(w[:, 0] == d)
        i, j = np.triu_indices(len(k), 1)
        i, j = k[i], k[j]
        m = (np.abs(tilt[i] - tilt[j]) < near) & (np.abs(w[i, 2] - w[j, 2]) < depth)
        x = w[i[m], 3] - w[j[m], 3]
        a, b, n = a + x @ (y[i[m]] - y[j[m]]), b + x @ x, n + m.sum()
    return a / b, n


def say(word, b):
    b = np.array(b)
    z = (rng.choice([-1, 1], (40000, len(b))) * b).mean(1)
    k = b[rng.integers(len(b), size=(4000, len(b)))].mean(1)
    print(f"   {word}: slope {b.mean():+.2f} ({np.quantile(k, .025):+.2f} to {np.quantile(k, .975):+.2f}), below zero on {(b < 0).sum()} of {len(b)}, two-sided p {np.mean(np.abs(z) >= abs(b.mean())):.4f}", flush=True)


for near, depth in ((10, 50), (5, 30), (5, 1e9), (360, 1e9)):
    print(f"pairs of one dive, tilt within {near} degrees, depth within {depth:.0f} m, {sum(slope(D[t][0], D[t][1][:, 0], np.degrees(D[t][1][:, 2]), near, depth)[1] for t in first)} pairs" if near < 360 else "all pairs of one dive, nothing matched")
    for word, j in (("sideways", 0), ("up and down", 1)):
        say(word, [slope(D[t][0], D[t][1][:, j], np.degrees(D[t][1][:, 2]), near, depth)[0] for t in first])
    print("   the three tags of the second plan, sideways: " + ", ".join(f"{t[2:]} {slope(D[t][0], D[t][1][:, 0], np.degrees(D[t][1][:, 2]), near, depth)[0]:+.2f}" for t in q.FAULTY if t in D))
