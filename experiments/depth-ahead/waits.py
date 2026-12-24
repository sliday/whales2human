"""How much of the forecast is left when the later whale comes later, or in another recording? Asked for in review. python3 waits.py"""
import numpy as np

from ahead import REPS, Later, slope

Q = Later("development")
x, y, _ = slope(Q, Q.W.plain())
b = (x * y).sum() / (x * x).sum()
P = Later("test")
d = P.W.plain()
D = P.draws(REPS)
name = P.W.file
other = name[P.i] != name[P.j]
print(f"{len(P.i)} pairs. Waits in minutes, 10, 25, 50, 75, 90%: {np.percentile(P.wait, [10, 25, 50, 75, 90]).round(1).tolist()}")
print(f"  under 5 minutes {np.sum(P.wait < 5)}, 12 minutes or more {np.sum(P.wait >= 12)}, both whales in one recording {np.sum(~other)}")
print(f"squared error taken off by {b:.2f} times the mean depth of the earlier whales")
for say, m in (("all", np.ones(len(P.i), bool)), ("12 minutes or more", P.wait >= 12), ("under 12 minutes", P.wait < 12), ("different recordings", other), ("one recording", ~other)):
    n = np.bincount(P.j[m], minlength=len(d))
    k = n > 0
    x, y = np.bincount(P.j[m], d[P.i[m]], len(d))[k] / n[k], d[k]
    day = np.unique(P.W.day[k], return_inverse=True)[1]
    e = np.bincount(day, y ** 2 - (y - b * x) ** 2), np.bincount(day, y ** 2)
    q = np.random.default_rng(1).integers(len(e[0]), size=(REPS, len(e[0])))
    lo, hi = np.percentile(e[0][q].sum(1) / e[1][q].sum(1), [2.5, 97.5])
    r = P.likeness(d, D, m)
    print(f"  {say}: {e[0].sum() / e[1].sum():.0%} ({lo:.0%} to {hi:.0%}), {k.sum()} later whales on {len(e[0])} days, correlation {r[0]:+.2f} ({r[1]:+.2f} to {r[2]:+.2f}), {m.sum()} pairs")
