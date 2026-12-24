"""After the review: the share of lunges in step by distance, companions against the first neighbours. Exploratory.

Usage: python3 -I experiments/lunge-together/distance.py DIR      (NumPy, SciPy, pandas)
Distances come from satellite fixes, joined by straight lines over up to 2 h. A fix can be off by tens of metres or more. In step: at the lag of the
vote, give or take 5 s. Chance: the other whale moved by 3 to 30 minutes, at that same lag. For the last lines only lunges within 10 minutes of a
fix of both whales count.
"""
import importlib.util
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("s", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
rng = np.random.default_rng(4)
for word, (a, b, _), lag in (("companions", s.PAIR, 2), ("neighbours", s.NEIGHBOURS[0], -22)):
    A, B = s.load(a), s.load(b)
    lo, mask = s.near(A, B, .5)
    x, y = s.inside(A[3], lo, mask), B[3]
    if len(x) > len(s.inside(B[3], lo, mask)):
        x, y = s.inside(B[3], lo, mask), A[3]
    at = [(np.interp(x, t, la), np.interp(x, t, lon)) for t, la, lon, _ in (A, B)]
    d = 111200 * np.hypot(at[0][0] - at[1][0], (at[0][1] - at[1][1]) * np.cos(np.radians(at[0][0])))
    fresh = np.all([np.abs(t[:, None] - x[None]).min(0) < 600 for t in (A[0], B[0])], 0)
    hit = lambda x, y: np.array([np.abs(v - y - lag).min() <= s.WIDE for v in x])
    real, null = hit(x, y), np.mean([hit(x, y + rng.choice([-1, 1]) * rng.uniform(180, 1800)) for _ in range(300)], 0)
    for note, k in (("", np.ones(len(x), bool)), (", near a fix of both", fresh)):
        for u, v in ((0, 100), (100, 200), (200, 500)):
            m = k & (d >= u) & (d < v)
            if m.any():
                print(f"{word}{note}, {u} to {v} m: {real[m].sum()} of {m.sum()} in step ({100 * real[m].mean():.0f}%), by chance {100 * null[m].mean():.0f}%")
