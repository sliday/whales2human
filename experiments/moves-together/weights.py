"""What the likeness of far whales and of whales on the same way owes to the weight of a day. After review, no vote.    python3 weights.py whales.csv [...]

weight     root n: as planned, a station-day with n pairs weighs root n.  pairs: every pair alike.  days: every station-day alike.
resampled  station-days, or station-weeks
less the hour   from each whale the mean of the whales in other recordings of the station within 2 hours is taken out first (for course: the common
           velocity that fits them best). What is left is what two whales share beyond the hour of the place."""
import sys

import numpy as np

from reach import FAR, NEAR, distance
from review import M, pairs, read

HOURS, CLEAR, LINE = 1.5, .5, .5                                              # as in company.py of #2158


def likeness(p, w, group, day, root):
    """sum of products and of weights per group, days weighed by n ** (root - 1)"""
    n = np.bincount(day)[day] ** (root - 1.0)
    total = group.max() + 1
    return np.bincount(group, p * n, total), np.bincount(group, w * n, total)


def boot(parts, level, reps=10000):
    total = max(len(a) for a, _ in parts)
    parts = [(np.pad(a, (0, total - len(a))), np.pad(b, (0, total - len(b)))) for a, b in parts]
    r = np.random.default_rng(0).integers(total, size=(reps, total))
    with np.errstate(all="ignore"):
        x = [np.append(a.sum() / b.sum(), a[r].sum(1) / b[r].sum(1)) for a, b in parts]
    x.append(x[0] - x[1])
    return "   ".join("%+.2f (%+.2f to %+.2f)" % (v[0], *np.nanpercentile(v[1:], [50 - level / 2, 50 + level / 2])) for v in x)


def less_hour(D, gap, same_station):
    y = D["y"].copy()
    a = np.radians(D["bear"])
    for q in range(4):
        v, g = D["y"][q], np.isfinite(D["y"][q])
        for i in np.flatnonzero(g):
            k = np.flatnonzero(same_station[i] & g & (abs(gap[i]) <= 2) & (D["file"] != D["file"][i]))
            if len(k) < 3:
                y[q, i] = np.nan
            elif q:
                y[q, i] = v[i] - v[k].mean()
            else:
                X = np.stack([np.cos(a[k]), np.sin(a[k])], 1)
                b = np.linalg.solve(X.T @ X + np.eye(2), X.T @ v[k])
                y[q, i] = v[i] - b @ [np.cos(a[i]), np.sin(a[i])]
    return y


for path in sys.argv[1:]:
    D = read(path)
    print(path)
    day = np.unique(D["day"], return_inverse=True)[1]
    station = np.array([d[:-8] for d in D["day"]])
    week = np.unique([f"{s} {np.datetime64(f'{d[-8:-4]}-{d[-4:-2]}-{d[-2:]}').astype(int) // 7}" for s, d in zip(station, D["day"])], return_inverse=True)[1]
    ok, gap = pairs(D, False)
    one = np.tri(len(gap), k=-1, dtype=bool)
    together, d = ok & (D["file"][:, None] == D["file"]) & one, distance(D)
    angle, c = np.cos(np.radians(D["bear"][:, None] - D["bear"])), D["y"][0]
    clear = np.nan_to_num(abs(c)) > CLEAR
    way = ok & one & (abs(gap) <= HOURS) & clear & clear[:, None] & (abs(angle) > LINE)
    along = np.nan_to_num(c[:, None] * c) * angle > 0
    rest = less_hour(D, gap, station[:, None] == station)
    for title, names, qs, parts in (("Reach: closer than 1.5 km, 3 km apart or more, difference", "near far", (0, 3), (together & (d < NEAR), together & (d >= FAR))),
                                    ("Way: same, opposite, difference", "same opposite", (1, 3), (way & along, way & ~along))):
        print(" " + title + ", 97.5%")
        for q in qs:
            for lab, y, root, unit in (("as planned", D["y"], .5, day), ("station-weeks", D["y"], .5, week), ("every pair alike", D["y"], 1, day), ("every day alike", D["y"], 0, day), ("less the hour", rest, .5, day)):
                out, count = [], []
                for m in parts:
                    i, j = np.nonzero(m & np.isfinite(y[q])[None] & np.isfinite(y[q])[:, None])
                    k = angle[i, j] if q == 0 else np.ones(len(i))
                    out.append(likeness(y[q][i] * y[q][j] * k, k ** 2, unit[i], day[i], root))
                    count.append(len(i))
                print(f"  {M[q]:7s} {lab:17s} {boot(out, 97.5)}   {count[0]} and {count[1]} pairs")
            gaps = []
            for m in parts:
                i, j = np.nonzero(m & np.isfinite(D["y"][q])[None] & np.isfinite(D["y"][q])[:, None])
                if q:
                    gaps.append(likeness(abs(D["y"][q][i] - D["y"][q][j]), np.ones(len(i)), day[i], day[i], .5))
            if q:
                print(f"  {M[q]:7s} {'mean difference':17s} {boot(gaps, 97.5)}   0 is the same, in units of the usual spread")

print("Course by the side of the recorder, all tables together, root n, 95%")
Ds = [read(p) for p in sys.argv[1:]]
for name, side in (("less than 90 degrees apart", True), ("90 degrees apart or more", False)):
    for lab, lo, hi in (("closer than 2.4 km", 0, 2.4), ("2.4 km apart or more", 2.4, 99), ("3 km apart or more", 3, 99)):
        P, W, days, n, first = [], [], [], 0, 0
        for D in Ds:
            day = np.unique(D["day"], return_inverse=True)[1]
            ok, gap = pairs(D, False)
            angle, d, y = np.cos(np.radians(D["bear"][:, None] - D["bear"])), distance(D), D["y"][0]
            m = ok & (D["file"][:, None] == D["file"]) & np.tri(len(gap), k=-1, dtype=bool) & (d >= lo) & (d < hi) & ((angle > 0) == side)
            i, j = np.nonzero(m & np.isfinite(y)[None] & np.isfinite(y)[:, None])
            p, w = likeness(y[i] * y[j] * angle[i, j], angle[i, j] ** 2, day[i], day[i], .5) if len(i) else (np.zeros(1), np.zeros(1))
            P.append(p), W.append(w)
            n += len(i)
        a = np.concatenate(P), np.concatenate(W)
        print(f"  {name:27s} {lab:21s} {boot([a, a], 95).split('   ')[0]}   {n} pairs")
