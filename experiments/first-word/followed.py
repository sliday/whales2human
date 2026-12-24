"""After review: only exchanges that are followed by another listed one on the same tag within 10 minutes, so that the end lies in listened time.

Usage: python3 -I followed.py S19A.csv S06_DIR S06_NEW_DIR
"""
import collections
import csv
import importlib.util
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
E = s.load()
C = collections.defaultdict(list)
with open(sys.argv[1]) as f:
    r = csv.reader(f)
    next(r)
    for x in r:
        if x[4] in ("1.0", "0.0") and not (x[0] == "sw106a" and float(x[1]) > 30625):
            C[x[0][2:].lstrip("0")].append(float(x[1]))
keep, seen = [], collections.Counter()
for e in E:
    t = np.sort(C[e[0]])
    cut = [0, *(np.flatnonzero(np.diff(t) > s.QUIET) + 1), len(t)]
    k = seen[e[0]]
    seen[e[0]] += 1
    if k + 2 < len(cut) and t[cut[k + 1]] - t[cut[k + 1] - 1] <= 600:
        keep.append(e)
z = np.array([s.tie(keep, s.deal(keep)) for _ in range(5000)])
b = s.tie(keep)
f = lambda v: 100 * (np.exp(v) - 1)
print(f"{len(keep)} of {len(E)} exchanges are followed by another within 10 minutes: each click more in the first call goes with an exchange {f(b):+.1f}% longer (chance from {f(np.quantile(z, .025)):+.1f} to {f(np.quantile(z, .975)):+.1f}), two-sided p {(1 + (np.abs(z - z.mean()) >= abs(b - z.mean())).sum()) / 5001:.2f}")
