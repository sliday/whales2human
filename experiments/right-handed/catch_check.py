"""Second calculation for the third plan, no shared code. Usage: catch_check.py S06_DIR S06_NEW_DIR clall.txt

Side from the raw axes at the moment the back turns down. Catch: fewer than half of the usual clicks in the 20 s around it.
"""
import glob
import re
import sys
from collections import defaultdict

import numpy as np
import scipy.io

NAME = dict(p.split(":") for p in "14_114a:SOPH 14_114b:JOCASTA 14_119b:TBB 15_078a:FORK 15_085a:FORK 15_090b:FORK 15_091a:TBB 15_097a:TBB 15_100a:LAIUS 15_100b:SOPH 16_133a:JOCASTA 16_134a:LAIUS".split())
clicks = defaultdict(list)
with open(sys.argv[3]) as f:
    next(f)
    for line in f:
        p = line.split()
        if p[2][1:5] in ("sw14", "sw15", "sw16"):
            clicks[p[2].strip('"')].append(float(p[1]))
who = defaultdict(lambda: ([], []))
for path in sorted(glob.glob(sys.argv[1] + "/*.mat") + glob.glob(sys.argv[2] + "/*.mat")):
    tag = re.search(r"(sw\d\d_\d+[a-d])", path)[1]
    t = np.sort(clicks.get("sw16_134ad" if tag == "sw16_134a" else tag, []))
    if len(t) < 1000 or tag == "sw16_115b":
        continue
    m = scipy.io.loadmat(path, variable_names=["Aw", "p", "fs"])
    fs = float(m["fs"][0][0])
    n = int(len(m["p"]) / fs)
    cut = (np.arange(n + 1) * fs).astype(int)
    a = np.add.reduceat(np.nan_to_num(m["Aw"]), cut[:-1], 0)[:n]
    p = np.nan_to_num(m["p"].ravel())[cut[:-1]]
    lean = np.degrees(np.arctan2(a[:, 1], a[:, 2]))
    flat = np.hypot(a[:, 1], a[:, 2]) / np.maximum(np.linalg.norm(a, axis=1), 1e-9) > .5
    out = ([], [])
    for i in range(60, n - 20):
        if abs(lean[i]) > 135 and abs(lean[i - 1]) <= 135 and p[i] > 100 and t[0] + 60 < i < t[-1] - 60:
            back = np.abs(lean[i - 60:i])[::-1]
            up = np.flatnonzero(back < 45)
            if not len(up) or not flat[i - up[0] - 1:i + 1].all() or len(set(np.sign(lean[i - up[0]:i + 1]))) > 1 or (back[:up[0]] > 135).any():
                continue
            near = np.searchsorted(t, i + 15) - np.searchsorted(t, i - 5)
            usual = np.median(np.diff(t[max(0, np.searchsorted(t, i) - 60):np.searchsorted(t, i) + 60]))
            out[int(near > 10 / usual)].append(np.sign(lean[i]))
    if min(map(len, out)) >= 5:
        for k in (0, 1):
            who[NAME.get(tag[2:], tag)][k].append(np.mean(out[k]))
x = np.array([[np.mean(v[0]), np.mean(v[1])] for v in who.values()])
d = x[:, 0] - x[:, 1]
z = np.random.default_rng(2).choice([-1, 1], (20000, len(d))) @ d
print(f"{len(x)} whales: at a catch {50 + 50 * x[:, 0].mean():.1f}% by the left side, away from it {50 + 50 * x[:, 1].mean():.1f}%, difference {50 * d.mean():+.1f} points (error {50 * d.std(ddof=1) / np.sqrt(len(d)):.1f}), two-sided p {np.mean(np.abs(z) >= abs(d.sum()) - 1e-12):.3f}")
