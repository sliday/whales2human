"""Hour and size of the model's main tide at every depth, added after the score.    python3 depths.py series.npz"""
import sys

import numpy as np

from water import FROM, HOURS

d = np.load(sys.argv[1])
_, i = np.unique(d["t"], return_index=True)
t = (d["t"][i] - FROM) / 3600
X = np.column_stack([np.ones(len(t))] + [g(2 * np.pi * t / p) for p in HOURS.values() for g in (np.cos, np.sin)])
for k in range(0, len(d["z"]), 2):
    (a, b), (c, e) = (np.linalg.lstsq(X, d[n][i][:, k], rcond=None)[0][1:3] for n in "uv")
    x, y = complex(a, b), complex(c, e)
    p, m = (x.conjugate() + 1j * y.conjugate()) / 2, (x + 1j * y) / 2
    print(f"{-d['z'][k]:5.0f} m  long axis {abs(p) + abs(m):.2f} m/s, strongest at {(np.angle(m) - np.angle(p)) / 2 % np.pi / 2 / np.pi * HOURS['M2']:.2f} h")
