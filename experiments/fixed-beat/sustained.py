"""Does the beat stretch when the heart has been slow for minutes? Usage: python3 -I sustained.py bw180905_53_400hz.rda bw180905_53_elg.rda

A heart takes minutes to fit its beat to a new rate, so single long gaps could hide a stretch. Here each beat is sorted by the mean gap over the two
minutes before it (at least five gaps of 3 to 20 s). Lowest and highest third, whole curve and its first 1.5 s, and the latencies beat by beat.
"""
import contextlib
import io
import pathlib
import runpy
import sys

import numpy as np

with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(str(pathlib.Path(__file__).with_name("blue.py")))
at, y, FS, cuts, stretch, inside, place, ok0 = (g[k] for k in ("at", "y", "FS", "cuts", "stretch", "inside", "place", "ok"))
rng = np.random.default_rng(5)
t = at / FS
past = np.full(len(t), np.nan)
for i in range(len(t)):
    d = np.diff(t[(t >= t[i] - 120) & (t <= t[i])])
    d = d[(d > 3) & (d < 20)]
    if len(d) >= 5:
        past[i] = d.mean()
ok = inside & np.isfinite(past)
q = np.quantile(past[ok], [1 / 3, 2 / 3])
A, B = ok & (past <= q[0]), ok & (past >= q[1])
ra, rb = np.median(past[A]), np.median(past[B])
r = np.log(rb / ra)
WA, WB = cuts(at[A]), cuts(at[B])
m = lambda W: np.median(W, 0)
again = lambda W: np.median(W[rng.integers(len(W), size=len(W))], 0)
for name, lo, hi in (("whole curve", -1, 3.5), ("first 1.5 s", -1, .5)):
    v = stretch(m(WA), m(WB), lo, hi)
    b = [stretch(again(WA), again(WB), lo, hi)[1] for _ in range(40)]
    print(f"mean gap over two minutes {ra:.1f} s ({A.sum()} beats) against {rb:.1f} s ({B.sum()}), {name}: stretch {v[1]:.3f} (95% {np.quantile(b, .025):.3f} to {np.quantile(b, .975):.3f}), likeness {v[0]:.2f}, exponent {np.log(v[1]) / r:+.3f}")
print(f"the same gaps would ask for a stretch of {np.exp(.5 * r):.2f} (Bazett), {np.exp(r / 3):.2f} (Fridericia), {np.exp(.435 * r):.2f} (brown bears over the year)")
first = place(0, -.6, -1)
sel = ok[ok0]
for axis, w, sign in ((2, .85, 1), (1, 1., 1), (1, 1.65, -1), (1, 2.45, 1), (2, 2.9, 1)):
    d = place(axis, w, sign) - first
    k = np.isfinite(d) & sel
    x, z = np.log(past[ok0][k]), np.log(d[k])
    b = [np.polyfit(x[i], z[i], 1)[0] for i in (rng.integers(k.sum(), size=k.sum()) for _ in range(1000))]
    print(f"mark {np.median(d[k]):.2f} s after the first trough, {k.sum()} beats: exponent on the mean gap {np.polyfit(x, z, 1)[0]:+.3f} ({np.quantile(b, .025):+.3f} to {np.quantile(b, .975):+.3f})")
