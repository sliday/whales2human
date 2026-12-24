"""The same question for the accepted hourly result (T-1929): is it a common change, or a common movement that lasts? hourly.py gps.csv
The weights there add up to less than one, so a steady movement leaves news. Here the plain change of velocity from one hour to the next."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared-turn"))
import shared_turn as s  # noqa: E402

rng = np.random.default_rng(5)
P = s.grid(s.load(sys.argv[1]))
N, w = s.news(P)
print("weights", w.round(2), "sum", w.sum().round(2))


def plain(f):
    return {k: {q: v for q in p if (v := f(p, q)) is not None} for k, p in P.items()}


have = lambda p, q, *d: all(q + x in p for x in d)
kinds = {"planned news": N,
         "plain change of velocity, last hour to next": plain(lambda p, q: (p[q + 1] - p[q]) - (p[q] - p[q - 1]) if have(p, q, 1, -1, -3) else None),
         "plain change, last three hours to next": plain(lambda p, q: (p[q + 1] - p[q]) - (p[q] - p[q - 3]) / 3 if have(p, q, 1, -1, -3) else None),
         "change of direction only, length one": plain(lambda p, q: (lambda a, b: a / max(np.hypot(*a), 1e-9) - b / max(np.hypot(*b), 1e-9))(p[q + 1] - p[q], p[q] - p[q - 1]) if have(p, q, 1, -1, -3) else None),
         "change of speed only": plain(lambda p, q: np.array([np.hypot(*(p[q + 1] - p[q])) - np.hypot(*(p[q] - p[q - 1])), 0]) if have(p, q, 1, -1, -3) else None)}
for name, M in kinds.items():
    D, A, B, g, e, who = s.pairs(P, M)
    for lo, hi in ((0, 5), (20, 300)):
        k = (D >= lo) & (D < hi)
        if name.endswith("speed only"):                                # no angle to turn: chance is a sign for each six hours
            _, j = np.unique(g[k], return_inverse=True)
            d = np.bincount(j, (A[k] * B[k]).sum(1))
            z = np.sqrt((A[k] ** 2).sum() * (B[k] ** 2).sum())
            null = rng.choice([-1, 1], (9999, len(d))) @ d / z
            r, p = d.sum() / z, (1 + (null >= d.sum() / z).sum()) / 10000
        else:
            r, p, _ = s.test(A[k], B[k], g[k], rng, 9999)
        print(f"  {name:45s} {lo}-{hi} km: {r:+.3f}, p {p:.4f}, {k.sum()} pair-hours")
