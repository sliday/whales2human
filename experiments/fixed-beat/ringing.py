"""Is the later part of the blue whale's beat only the ringing of its first part? Usage: python3 -I ringing.py bw180905_53_400hz.rda bw180905_53_elg.rda

What rings after one knock has a fixed ratio to the knock. So the strength of each swing of the mean curve is measured in beats after short,
middle and long gaps, in all three axes: the first part (-1 to .3 s), the middle (.3 to 1.6 s) and the last (1.6 to 3.5 s).
Each beat is projected on the mean curve of the beats that are not in its own third.
"""
import contextlib
import io
import pathlib
import runpy
import sys

import numpy as np

with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(str(pathlib.Path(__file__).with_name("blue.py")))
before, inside, at, cuts, T, y = (g[k] for k in ("before", "inside", "at", "cuts", "T", "y"))
rng = np.random.default_rng(3)
ok = inside & (before > 5.5) & (before < 18)
W, r = cuts(at[ok]), before[ok]
third = np.searchsorted(np.quantile(r, [1 / 3, 2 / 3]), r)
PART = {"first": (-1, .3), "middle": (.3, 1.6), "last": (1.6, 3.5)}
V = {}
for name, (lo, hi) in PART.items():
    w = (T >= lo) & (T < hi)
    v = np.empty(len(W))
    for k in range(3):
        m = np.median(W[third != k], 0)[w]
        v[third == k] = (W[third == k][:, w] * m).sum((1, 2)) / (m ** 2).sum()
    V[name] = v
for k, word in enumerate(("short", "middle", "long")):
    print(f"{word} gaps, {np.median(r[third == k]):.1f} s: " + ", ".join(f"{n} {np.median(v[third == k]):.2f}" for n, v in V.items()))
x = np.log(r) - np.log(r).mean()
for a, b in (("middle", "first"), ("last", "first"), ("last", "middle")):
    f = lambda i: np.log(np.median(V[a][i][third[i] == 2]) / np.median(V[b][i][third[i] == 2])) - np.log(np.median(V[a][i][third[i] == 0]) / np.median(V[b][i][third[i] == 0]))
    z = [f(rng.integers(len(r), size=len(r))) for _ in range(2000)]
    print(f"{a} over {b}, long gaps against short: x{np.exp(f(np.arange(len(r)))):.2f} (95% x{np.exp(np.quantile(z, .025)):.2f} to x{np.exp(np.quantile(z, .975)):.2f}); ringing asks for x1.00")
print("beat by beat, rank correlations: " + ", ".join(f"{a} and {b} {np.corrcoef(np.argsort(np.argsort(V[a])), np.argsort(np.argsort(V[b])))[0, 1]:+.2f}" for a, b in (("first", "middle"), ("first", "last"), ("middle", "last"))))
