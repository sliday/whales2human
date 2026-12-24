"""Checks chosen after the score: python3 -I after.py"""
import numpy as np

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as S                                                               # noqa: E402

R = S.load()
say = S.say
print("other limits for a large male")
for m in (.65, .7, .75, .85, .9, 1.0):
    say(f"  intervals below {m} s", S.units(R, keep=lambda r: r[4] < m))
print("\nslow whales: share of units whose mean interval is 0.8 s or more")
u = S.units(R, keep=lambda r: True)
slow = (u[3] >= np.log(.8)) * 1.
d, (lo, hi) = S.interval((u[0], u[1], u[2], slow, u[4]))
print(f"  by day {slow[u[2]].mean():.3f}, evening {slow[~u[2]].mean():.3f}, difference inside deployments {d:+.3f} ({lo:+.3f} to {hi:+.3f})")
print("\nother ways to count, intervals below 0.8 s")
F = [r for r in R if r[4] < S.SMALL]


def usual(rows, days=7.5):
    """as in T-2273: less the mean of all paces of the deployment within 7.5 days, five or more"""
    t = np.array([(np.datetime64(r[8]) - np.datetime64("2005-01-01")) / np.timedelta64(1, "D") for r in rows])
    dep, y = np.array([r[0] for r in rows]), np.log([r[4] for r in rows])
    out = []
    for k, r in enumerate(rows):
        near = (dep == r[0]) & (abs(t - t[k]) < days)
        if near.sum() >= 5:
            out.append((k, y[k] - y[near].mean()))
    return out


for name, rows in (("below 0.8 s", F), ("all paces", R)):
    q = usual(rows)
    k, e = np.array([x[0] for x in q]), np.array([x[1] for x in q])
    week = np.unique([f"{rows[i][1]} {(rows[i][2] - np.datetime64('2005-01-03')).astype(int) // 7}" for i in k], return_inverse=True)[1]
    day = np.array([rows[i][3] < 15 for i in k])
    say(f"  every piece, usual pace of 15 days, {name}", (np.zeros(len(k), int), week, day, e, None))
for n in (2, 4):
    w = np.unique([f"{x.split('_')[0]} {(np.datetime64(t) - np.datetime64('2005-01-03')).astype(int) // (7 * n)}" for x, t in zip(*(S.units(R)[i] for i in (0, 4)))], return_inverse=True)[1]
    v = S.units(R)
    say(f"  drawn in blocks of {n} weeks", (v[0], w, *v[2:]))
v = S.units(R)
middle = lambda z: np.median(z) if len(z) else np.nan
g = [middle(v[3][(v[0] == d) & v[2]]) - middle(v[3][(v[0] == d) & ~v[2]]) for d in np.unique(v[0])]
c = [min(((v[0] == d) & v[2]).sum(), ((v[0] == d) & ~v[2]).sum()) for d in np.unique(v[0])]
big = [x for x, n in zip(g, c) if n >= 5]
print(f"  middle values by deployment, 5 units or more each side: day shorter in {sum(x < 0 for x in big)} of {len(big)}")
say("  before 2015", S.units(R, keep=lambda r: r[4] < .8 and r[2] < np.datetime64("2015-01-01")))
say("  2015 to 2019", S.units(R, keep=lambda r: r[4] < .8 and r[2] >= np.datetime64("2015-01-01")))
for a, b in ((1, 4), (4, 7), (7, 10), (10, 13)):
    say(f"  months {a} to {b - 1}", S.units(R, keep=lambda r: r[4] < .8 and a <= int(str(r[2])[5:7]) < b))
print("\nif part of the paces were no sperm whales and had no day of their own")
d, (lo, hi) = S.interval(S.units(R))
for p in (.04, .08):
    print(f"  a true {100 * p:.0f}% would still lie outside the interval if at least {100 * lo / np.log(1 - p):.0f}% of the paces are sperm whales")
