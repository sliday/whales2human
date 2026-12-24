"""After the review: the blue whale with whole dives drawn, not single beats. Usage: python3 -I dives.py bw180905_53_400hz.rda bw180905_53_elg.rda      (NumPy, SciPy)"""
import contextlib
import io
import pathlib
import runpy
import sys

import numpy as np

here = pathlib.Path(__file__).parent
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(str(here / "blue.py"))
at, FS, cuts, stretch, inside, before, calm, t0 = (g[k] for k in ("at", "FS", "cuts", "stretch", "inside", "before", "calm", "t0"))
rng, t = np.random.default_rng(5), at / FS
dive = np.array([next((int(d) for a, b, d in zip(calm["start"], calm["stop"], calm["dive"]) if a <= v + t0 <= b), -1) for v in t])
past = np.full(len(t), np.nan)
for i in range(len(t)):
    d = np.diff(t[(t >= t[i] - 120) & (t <= t[i])])
    d = d[(d > 3) & (d < 20)]
    if len(d) >= 5:
        past[i] = d.mean()
names = np.unique(dive[dive >= 0])
for word, r, ok in (("gap before the beat", before, inside & (before > 5.5) & (before < 18)), ("mean gap over two minutes", past, inside & np.isfinite(past))):
    ok &= dive >= 0
    q = np.quantile(r[ok], [1 / 3, 2 / 3])
    A, B = ok & (r <= q[0]), ok & (r >= q[1])
    W = {i: c for i, c in zip(np.flatnonzero(ok), cuts(at[ok]))}
    pick = lambda m, who: np.array([W[i] for d in who for i in np.flatnonzero(m & (dive == d))])
    draws = [rng.choice(names, len(names)) for _ in range(150)]
    print(f"{word}: {np.median(r[A]):.1f} s ({A.sum()} beats from {len(set(dive[A]))} dives) against {np.median(r[B]):.1f} s ({B.sum()} from {len(set(dive[B]))}), {len(names)} dives in all")
    for name, lo, hi in (("whole curve", -1, 3.5), ("first half", -1, 1.25), ("second half", 1.25, 3.5)):
        k = stretch(np.median(pick(A, names), 0), np.median(pick(B, names), 0), lo, hi)[1]
        b = []
        for who in draws:
            u, v = pick(A, who), pick(B, who)
            if len(u) > 20 and len(v) > 20:
                b.append(stretch(np.median(u, 0), np.median(v, 0), lo, hi)[1])
        print(f"   {name}: stretch {k:.3f} (95% over dives {np.quantile(b, .025):.3f} to {np.quantile(b, .975):.3f})", flush=True)
