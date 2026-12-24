"""Chosen AFTER the score. Listener's calls second by second around the arrival, slow with slow; and only inside the field.

usage: python3 -I profile.py BOINGS_CSV      (needs boing.py and after.py beside it, numpy)
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import boing as b
import after

tr = b.load(sys.argv[1])
pr = b.pairs(tr)
print("seconds after arrival: ratio of observed to due, slow listener and slow neighbour")
for lo, hi in ((10, 20), (20, 30), (30, 45)):
    line = []
    for s in range(0, 90, 5):
        q = after.rows(tr, pr, window=(s, s + 5), lo=lo, hi=hi)
        q = q[q[:, 4] == 0]
        line.append(f"{s}:{q[:, 0].sum() / q[:, 1].sum():.2f}")
    print(f"  {lo}-{hi} km ", " ".join(line), flush=True)
rng = np.random.default_rng(2)
inside = lambda q: (np.abs(np.median(q[1])) < 10) & (np.abs(np.median(q[2])) < 29)
keep = [k for k, q in enumerate(tr) if inside(q)]
t2 = [tr[k] for k in keep]
q = after.rows(t2, b.pairs(t2), lo=10, hi=45)
print("both tracks centred inside the field of recorders, 10-45 km, 10-30 s:", after.r3(q[q[:, 4] == 0], rng))
q = after.rows(tr, pr, lo=10, hi=45)
z = q[q[:, 4] == 0]
p, k = np.unique(z[:, 5], return_inverse=True)
o, e = np.bincount(k, z[:, 0]), np.bincount(k, z[:, 1])
m = e >= 5
print(f"listeners with 5 or more calls due: {m.sum()}, fewer than due in {(o < e)[m].sum()}; half of all missing calls come from {np.searchsorted(np.cumsum(np.sort(e - o)[::-1]), (e - o).sum() / 2) + 1} listeners")
