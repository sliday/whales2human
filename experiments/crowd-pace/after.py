"""Readings after the score, none of them planned. python3 after.py [PACES]      PACES: folder of daylight.py (#2273), for noise and season off Virginia to Florida"""
import csv
import sys
import warnings

import numpy as np

import crowd
from crowd import GULF, NEW, NEAR, gulf, read_atlantic, slope

warnings.simplefilter("ignore")


def multi(y, X, unit, day, reps=3000):
    """change of the interval (%) for each doubling with other readings held fixed: first column of X is log2(1 + others)"""
    u, d = np.unique(unit, return_inverse=True)[1], np.unique(day, return_inverse=True)[1]
    c = np.bincount(u)
    A = np.column_stack([v - (np.bincount(u, v) / c)[u] for v in (*X.T, y)])
    A /= np.r_[1, A[:, 1:-1].std(0) + 1e-12, 1]
    m, p = d.max() + 1, A.shape[1] - 1
    S = np.array([A[d == q].T @ A[d == q] for q in range(m)])
    f = lambda T: 100 * np.expm1(np.linalg.solve(T[:p, :p], T[:p, p])[0])
    rng = np.random.default_rng(0)
    b = [f(S[rng.integers(m, size=m)].sum(0)) for _ in range(reps)]
    return f(S.sum(0)), *np.percentile(b, [2.5, 97.5]), len(y), m


def show(name, r):
    print(f"  {name:66s} {r[0]:+.1f}% ({r[1]:+.1f} to {r[2]:+.1f}), {r[3]} whales, {r[4]} days")


G, k, y, n, once, apart, unit, day = gulf(NEW)
x = np.log2(1 + n)
print("Gulf of Mexico, new hours")
show("as scored, here with 95% bounds", slope(y, n, unit, day))
# within a day: only days with two whales or more differ from their own mean
show("against other whales of the same day only", slope(y, n, day, day))
sound = np.array([[float(v) for v in list(r.values())[1:]] for s in NEW for r in csv.DictReader(open(GULF / f"sound-{s}.csv"))])[k]
heard = np.array([[float(r["halves"]), float(r["level"]), float(r["noise"])] for s in NEW for r in csv.DictReader(open(GULF / f"heard-{s}.csv"))])[k]
m = np.isfinite(sound).all(1) & np.isfinite(heard).all(1)
show("noise in six bands held fixed", multi(y[m], np.column_stack([x, sound[:, :6]])[m], unit[m], day[m]))
show("lost clicks, loudness and noise of the whales' band held fixed", multi(y[m], np.column_stack([x, heard])[m], unit[m], day[m]))
hour = ((G.first[k] + G.last[k]) / 7200 - 88 / 15) % 24 * np.pi / 12
show("hour of the day held fixed", multi(y, np.column_stack([x, np.cos(hour), np.sin(hour), np.cos(2 * hour), np.sin(2 * hour)]), unit, day))
t = (G.first[k] + G.last[k]) / 2
season = np.column_stack([np.where(unit == s, ((t - t[unit == s].mean()) / 86400 / 60) ** p, 0) for s in np.unique(unit) for p in (1, 2, 3)])
show("season held fixed (a curve for each array and year)", multi(y, np.column_stack([x, season]), unit, day))
# faster clicks are found more easily, so a fast hour could look like a crowded one: count as if all had one pace
near = [(unit == unit[i]) & (G.first[k] < G.last[k[i]] + NEAR) & (G.last[k] > G.first[k[i]] - NEAR) for i in range(len(k))]
shared = np.array([y[q].mean() for q in near]) - np.array([y[unit == u].mean() for u in unit])
for e in (0.6, 1.9):
    show(f"whales counted as if all clicked alike, elasticity {e}", slope(y, np.maximum(0, (1 + n) * np.exp(e * shared) - 1), unit, day))
# whales before and after, not now
gone = np.array([(q & ~((G.first[k] < G.last[k[i]]) & (G.last[k] > G.first[k[i]]))).sum() - 0 for i, q in enumerate(near)])
show("whales that are heard within half an hour, but not with this one", slope(y[once == 0], gone[once == 0], unit[once == 0], day[once == 0]))

# how much of the likeness is the company
ok = np.zeros(len(G.t), bool)
ok[k] = True
X = np.full(len(G.t), np.nan)
X[k] = x
f = np.full(len(X), np.nan)
for u in np.unique(G.day[k]):
    a, b = ok & (G.day != u), ok & (G.day == u)
    f[b] = np.column_stack([np.ones(b.sum()), X[b], X[b] ** 2]) @ np.linalg.lstsq(np.column_stack([np.ones(a.sum()), X[a], X[a] ** 2]), G.z[a], rcond=None)[0]
rest = G.z - f
rest = (rest - rest[ok].mean()) / rest[ok].std()
i, j = G.I, G.J
for name, z in (("as measured", G.z), ("company taken out", rest)):
    a = G.alike(z[i], z[j], i, j)
    print(f"  likeness of whales heard at once, {name}: {a[0]:+.2f} ({a[1]:+.2f} to {a[2]:+.2f})")
print(f"  squared error of the pace taken off by the company, each day foretold without itself: {100 * (1 - ((G.z - f)[ok] ** 2).sum() / (G.z[ok] ** 2).sum()):.1f}%")

print("Off Virginia to Florida")
A = read_atlantic()["Off Virginia to Florida"]
y, n, unit, day = A[0].astype(float), A[1].astype(float), A[2], A[3]
site = np.array([u.split("A")[0] for u in unit])
show("as scored, here with 95% bounds", slope(y, n, unit, day))
show("against other whales of the same day only", slope(y, n, day, day))
show("intervals below 0.8 s", slope(*(v[y < np.log(0.8)] for v in (y, n, unit, day))))
for s in np.unique(site):
    q = site == s
    if q.sum() > 100:
        show(f"{s}, {100 * (n[q] >= 3).mean():.0f}% with three others or more", slope(y[q], n[q], unit[q], day[q]))
if len(sys.argv) > 1:
    sys.path.insert(0, sys.argv[1])
    from daylight import load
    d = load("Off Virginia to Florida")
    show("noise and loudness held fixed", multi(y, np.column_stack([np.log2(1 + n), d["noise"], d["loud"]]), unit, day))
    h = d["solar"] * np.pi / 12
    show("hour of the day held fixed", multi(y, np.column_stack([np.log2(1 + n), np.cos(h), np.sin(h), np.cos(2 * h), np.sin(2 * h)]), unit, day))
    month = np.array([f"{u} {int(v // 720)}" for u, v in zip(d["unit"], d["t"])])
    show("against whales of the same 30 days", slope(y, n, month, day))
for g in ("Northeast Channel", "Inside the Gulf of Maine"):
    y, n, unit, day = read_atlantic()[g]
    y, n = y.astype(float), n.astype(float)
    print(g)
    show("intervals below 0.8 s", slope(*(v[y < np.log(0.8)] for v in (y, n, unit, day))))
    show("against other whales of the same day only", slope(y, n, day, day))
