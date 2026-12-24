"""Do whales in the Gulf of Mexico click faster by day too? See plan-day.md.

    python3 day.py power     the same rule with the clock of every week turned by a random amount, and an effect planted
    python3 day.py score     the test and the readings without a vote"""
import sys
from pathlib import Path

import numpy as np

from pace import Gulf

SITES = "canyon2018", "rest2018", "canyon2019", "slope2019"
EAST = -88.0                                              # degrees, both arrays lie within half a degree of it: two minutes
DAY, EVENING, SEASON = (6, 15), (18, 24), 7.5 * 86400     # as in the tests of #2273
G = Gulf(Path(__file__).resolve().parent, SITES)
MID = (G.first + G.last) / 2
ARRAY = np.array(["canyon", "canyon", "canyon", "slope"])[G.site]
PACE = np.array([np.median(p) if len(p) else np.nan for p in G.p])
WEEK = np.unique([f"{a} {int(t // 604800)}" for a, t in zip(ARRAY, MID)], return_inverse=True)[1]
SOLAR = (MID / 3600 + EAST / 15) % 24


def usual():
    out = np.full(len(MID), np.nan)
    for a in np.unique(ARRAY):
        k = np.flatnonzero((ARRAY == a) & G.good)
        near = abs(MID[k][:, None] - MID[k]) < SEASON
        n = near.sum(1)
        out[k] = np.where(n >= 5, PACE[k] - near @ PACE[k] / n, np.nan)
    return out


def contrast(y, solar, keep=None, w=None, reps=4000, seed=0):
    """mean by day less mean in the evening, whole weeks drawn"""
    k = np.isfinite(y) & (True if keep is None else keep)
    w = np.ones(len(y)) if w is None else w
    a, b = (k & (solar >= lo) & (solar < hi) for lo, hi in (DAY, EVENING))
    s = [np.bincount(WEEK, w * m * (np.where(k, y, 0) if v else 1), WEEK.max() + 1) for m in (a, b) for v in (1, 0)]
    use = (s[1] + s[3]) > 0
    s = [x[use] for x in s]
    r = np.random.default_rng(seed).integers(use.sum(), size=(reps, use.sum()))
    with np.errstate(all="ignore"):
        boot = s[0][r].sum(1) / s[1][r].sum(1) - s[2][r].sum(1) / s[3][r].sum(1)
        v = s[0].sum() / s[1].sum() - s[2].sum() / s[3].sum()
    return v, *np.nanpercentile(boot, [2.5, 97.5]), int(a.sum()), int(b.sum()), int((s[1] > 0).sum()), int((s[3] > 0).sum())


def say(name, r):
    p = lambda x: f"{100 * np.expm1(x):+.0f}%"
    print(f"{name:34s} {p(r[0])} ({p(r[1])} to {p(r[2])}), {r[3]} whales by day in {r[5]} weeks, {r[4]} in the evening in {r[6]} weeks")
    return r


def power(reps=400):
    y, rng = usual(), np.random.default_rng(1)
    for effect in (0.0, -0.04, -0.09, -0.17):
        held = np.zeros(reps, bool)
        for q in range(reps):
            solar = (SOLAR + rng.uniform(0, 24, WEEK.max() + 1)[WEEK]) % 24
            z = y + np.log1p(effect) * ((solar >= DAY[0]) & (solar < DAY[1]))
            held[q] = contrast(z, solar, reps=400, seed=q)[2] < 0
        print(f"planted {100 * effect:+.0f}%: held in {100 * held.mean():.0f}% of {reps} draws")
    a, b = ((SOLAR >= lo) & (SOLAR < hi) & np.isfinite(y) for lo, hi in (DAY, EVENING))
    print(f"{a.sum()} whales by day in {len(set(WEEK[a]))} weeks, {b.sum()} in the evening in {len(set(WEEK[b]))} weeks")


def score():
    y = usual()
    r = say("TEST  both arrays, all hours", contrast(y, SOLAR))
    print("  ->", "no verdict, fewer than ten weeks" if min(r[5:]) < 10 else "HELD" if r[2] < 0 else "THE OPPOSITE" if r[1] > 0 else "not confirmed")
    date = np.unique([f"{a} {int((t / 3600 + EAST / 15) // 24)}" for a, t in zip(ARRAY, MID)], return_inverse=True)[1]
    w = np.zeros(len(y))
    for lo, hi in (DAY, EVENING):
        m = np.isfinite(y) & (SOLAR >= lo) & (SOLAR < hi)
        w[m] = 1 / np.bincount(date[m])[date[m]]
    say("every day once", contrast(y, SOLAR, w=w))
    say("Canyon 2018", contrast(y, SOLAR, G.site < 2))
    say("Canyon and Slope 2019 to 2020", contrast(y, SOLAR, G.site >= 2))
    say("intervals below 0.8 s", contrast(y, SOLAR, PACE < np.log(0.8)))
    for h in range(0, 24, 3):
        m = np.isfinite(y) & (SOLAR >= h) & (SOLAR < h + 3)
        print(f"  {h:2d} to {h + 3:2d} hours: {100 * np.expm1(y[m].mean()):+5.1f}%, {m.sum()} whales")
    X = np.stack([f(2 * np.pi * k * SOLAR / 24) for k in (1, 2) for f in (np.cos, np.sin)] + [np.ones(len(y))], 1)
    ok, out = np.isfinite(y), np.full(len(y), np.nan)
    for v in np.unique(WEEK):                             # the curve of the day, without the week in question
        m = ok & (WEEK != v)
        out[WEEK == v] = (y - X @ np.linalg.lstsq(X[m], y[m], rcond=None)[0])[WEEK == v]
    k = ok[G.I] & ok[G.J]
    i, j = G.I[k], G.J[k]
    for name, z in (("before", y), ("after", out)):
        v = z / np.nanstd(z)
        a, lo, hi = G.alike(v[i], v[j], i, j)[:3]
        print(f"likeness of whales heard at once, {name} the curve of the day is taken out: {a:+.2f} ({lo:+.2f} to {hi:+.2f})")


if __name__ == "__main__":
    power() if sys.argv[1] == "power" else score()
