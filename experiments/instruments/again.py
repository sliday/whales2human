"""Is it the same whale heard again? Added after the score.    python3 again.py HOURS.csv PACE.csv COURSE.csv

A whale that swims on is later found ahead. So one that is behind an earlier one, on the side the earlier one came from, is another, unless the
first turned back. Here only such earlier whales foretell. Then the others alone, among which the whale itself may be. 95% intervals.

Corrected on 2026-12-24: "one recording, surely two" is not sure, one whale that pauses gives two rows. together.py has whales heard at the same time."""
import sys

import numpy as np

import forecast as f


def before(behind):
    def g(h, b, v, course, lo=f.LO, hi=f.HI, apart=f.APART):
        gap, a = h[:, None] - h, b[:, None] - b                                   # row: the whale to be foretold, column: an earlier one
        t = (a + 180) % 360 - 180
        k = (gap >= lo) & (gap <= hi) & (abs(t) >= apart) & ((t * drift < 0) == behind)
        c = np.cos(np.radians(a)) if course else np.ones(a.shape)
        return np.array([(v[m] * c[i, m]).mean() if m.any() else np.nan for i, m in enumerate(k)])
    return g


H, D = f.read(sys.argv[1]), f.read(sys.argv[3])
usual = f.before
for name, behind in (("earlier whales, this one behind them", True), ("earlier whales, this one ahead of them", False)):
    parts = []
    for s in sorted(set(D["season"])):
        d = {k: v[D["season"] == s] for k, v in D.items()}
        drift = d["z"]
        early = before(behind)(d["hour"], d["bearing"], d["z"], True)
        m = np.isfinite(early)
        if m.sum() < 5:
            continue
        week = (d["hour"][m] // 168).astype(int) * 10 + sorted(set(D["season"])).index(s)
        parts.append((d["z"][m] / d["z"][m].std(), early[m] / d["z"][m].std(), week))
    y, early, week = (np.concatenate(p) for p in zip(*parts))
    e = f.errors(dict(y=y, early=early, week=week), {"none": np.zeros((len(y), 1))})
    print(f"course, {name}: {len(y)} whales, {len(np.unique(week))} weeks, error against the usual value " + "{:+.1%} ({:+.1%} to {:+.1%})".format(*f.against(e, "earlier whales", "usual", week, 95)))

# likeness of the drifts of two whales, 0 none, 1 the same: one recording, so two for certain, against whales 0.2 to 1.5 hours apart
z = D["z"].copy()
for s in set(D["season"]):
    z[D["season"] == s] /= z[D["season"] == s].std()
gap, a = D["hour"][:, None] - D["hour"], (D["bearing"][:, None] - D["bearing"] + 180) % 360 - 180
site, one, n = D["season"][:, None] == D["season"], D["recording"][:, None] == D["recording"], np.arange(len(z))
week, c = (D["hour"] // 168).astype(int) * 10 + np.unique(D["season"], return_inverse=True)[1], np.cos(np.radians(a))
later = site & (gap >= f.LO) & (gap <= f.HI) & (abs(a) >= f.APART)
for name, k in (("one recording, surely two", one & (n[:, None] > n) & (abs(a) >= f.APART)), ("later one behind", later & (a * D["z"] < 0)), ("later one ahead", later & (a * D["z"] > 0))):
    i, j = np.nonzero(k)
    u, g = np.unique(week[i], return_inverse=True)
    w = 1 / np.sqrt(np.bincount(g))
    p, q = w * np.bincount(g, z[i] * z[j] * c[i, j]), w * np.bincount(g, c[i, j] ** 2)
    r = np.random.default_rng(0).integers(len(u), size=(f.REPS, len(u)))
    x = np.percentile(p[r].sum(1) / q[r].sum(1), [2.5, 97.5])
    print(f"likeness of course, {name}: {p.sum() / q.sum():+.2f} ({x[0]:+.2f} to {x[1]:+.2f}), {len(i)} pairs, {len(u)} weeks")
