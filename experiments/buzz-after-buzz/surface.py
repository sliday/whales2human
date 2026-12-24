"""Chosen after the score, after @sergey-nechaev's review: the same test without buzzes that begin near the surface.

python -I surface.py D             the score with buzzes from any depth, from 10 m and from 100 m
python -I surface.py D --power     what the test from 100 m can find, at wrong clocks only
A buzz has the depth that S429C lists for its first click. Shallower ones are dropped for caller and listener alike."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import more_dates as md  # noqa: E402

folder, a1 = Path(sys.argv[1]), md.a1
R, loud = md.load(folder)
a1.bad_times = lambda R, pairs: {k: np.unique(np.r_[v, loud.get(k, [])]) for k, v in md.PLAIN(R, pairs).items()}
depth = {k: {} for k in R}
with open(folder / "clall.txt") as f:
    next(f)
    for line in f:
        _, t, tag, z = line.split()
        if tag[1:-1] in depth and z != "NA":
            depth[tag[1:-1]][float(t)] = float(z)
name = {(len(v), v[0]): k for k, v in R.items()}
plain, limit = a1.buzzes, -np.inf


def buzzes(t):
    s, e = plain(t)
    keep = np.array([depth[name[len(t), t[0]]][x] >= limit for x in s], bool)
    return s[keep], e[keep]


a1.buzzes = buzzes
if "--power" in sys.argv:
    limit = 100
    a1.calibrate(a1, R, md.PAIRS)
else:
    for k in R:
        s, e = plain(R[k])
        z = np.array([depth[k][x] for x in s])
        print(f"   {k}: {len(s)} buzzes, {(z < 10).sum()} from above 10 m, {(z < 100).sum()} from above 100 m"
              + (f", lasting {np.median((e - s)[z < 10]):.1f} s against {np.median((e - s)[z >= 100]):.1f} s from 100 m" if (z < 10).sum() > 20 else ""))
    ws = np.r_[0., a1.c.WRONG]
    for limit in (-np.inf, 10, 100):
        _, _, dates, S, D = a1.evaluate(R, md.PAIRS, a1, ws)
        q = S["N"][:, 0] >= 20
        near = a1.fill(D["near"][q]).mean(0)
        (t, p), (c, pc) = a1.p_at(D["near"], q, 0), a1.p_at(D["contrast"], q, 0)
        print(f"   buzzes from {max(limit, 0):3.0f} m: {S['N'][q, 0].sum():4.0f} events ({', '.join(f'{n:.0f}' for n in S['N'][q, 0])})  {t:+.4f}, wrong clocks {near[1:].mean():+.4f}, p {p:.4f}"
              f"   less the later window {c:+.4f}, p {pc:.4f}", flush=True)
