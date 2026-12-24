"""Second calculation, no shared code. Usage: check.py clall.txt   (NumPy)

Spread of ln(gap / next gap) against the length of the two. Under Weber's law it is the same at all lengths, slope 0.
"""
import sys
from collections import defaultdict

import numpy as np

rng = np.random.default_rng(3)
t = defaultdict(list)
with open(sys.argv[1]) as f:
    next(f)
    for line in f:
        p = line.split()
        t[p[2]].append(float(p[1]))
out, level = [], []
for tag, x in t.items():
    g = np.diff(np.sort(np.array(x)))
    if len(g) < 500:
        continue
    a, b = g[4:-5:2], g[5:-4:2]  # pairs that do not overlap
    far = np.sqrt(g[1:-8:2][:len(a)] * g[8::2][:len(a)]) if len(g[8::2]) >= len(a) else None
    if far is None:
        continue
    ok = (a > .1) & (b > .1) & (a < 4) & (b < 4) & (far > .25) & (far < 2.2)  # the length is judged by gaps further off
    r, m = np.abs(np.log(a / b))[ok], np.log(far[ok])
    if len(r) < 1000:
        continue
    q = np.quantile(m, np.linspace(0, 1, 9))
    k = np.clip(np.searchsorted(q, m, "right") - 1, 0, 7)
    x = np.array([np.median(m[k == i]) for i in range(8)])
    y = np.array([np.median(r[k == i]) for i in range(8)])
    if np.ptp(x) > np.log(1.5) and (y > 0).all():
        out.append(1 + np.polyfit(x, np.log(y), 1)[0])
        level.append(100 * 1.4826 * np.median(r) / np.sqrt(2))
out = np.array(out)
b = out[rng.integers(len(out), size=(5000, len(out)))].mean(1)
print(f"{len(out)} tags: beta {out.mean():.2f} (95% {np.quantile(b, .025):.2f} to {np.quantile(b, .975):.2f}), median {np.median(out):.2f}, error of one gap {np.median(level):.1f}%")
