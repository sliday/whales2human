"""What does the hour bring? Three candidates, from the table of hour.py.    python3 cause.py whales.csv

1. The hunting depth. Whales near one another in time hunt at like depths, and a deeper whale clicks faster. Is the shared pace only the shared depth?
   A cubic in the whale's own depth is taken out of its pace.
2. The clock. Whales of other days, three days away or more, heard within an hour of the same time of day.
3. The season. Whales three to ten days away.
Same yardstick as hour.py: 0 no relation, 1 the same. Every whale counts once, a station-day by the root of its whales."""
import csv
import sys

import numpy as np

from moves import APART, boot


def like(a, b, use, day):
    """mean product of whale n's a and its partners' b, use: n x n"""
    k = use & np.isfinite(a)[:, None] & np.isfinite(b)[None]
    n = np.flatnonzero(k.any(1))
    if len(n) < 20:
        return None
    y = np.array([(a[i] * b[k[i]]).mean() for i in n])
    i = np.unique(day[n], return_inverse=True)[1]
    w = 1 / np.sqrt(np.bincount(i)[i])
    return (*boot(day[n], w * y, w), len(n))


def main(path):
    rows = list(csv.DictReader(open(path)))
    num = lambda k: np.array([float(r[k] or "nan") for r in rows])
    text = lambda k: np.array([r[k] for r in rows])
    hour, bear, day, site, file = num("hour"), num("bearing"), text("station_day"), text("station"), text("recording")
    both = np.isfinite(num("depth")) & np.isfinite(num("pace"))
    one = lambda x: (x - np.nanmean(x[both])) / np.nanstd(x[both])
    depth, pace = (one(np.where(both, num(k), np.nan)) for k in ("depth", "pace"))
    X = np.stack([depth[both] ** p for p in range(4)], 1)
    left = np.full(len(rows), np.nan)
    e = pace[both] - X @ np.linalg.lstsq(X, pace[both], rcond=None)[0]
    left[both] = e / e.std()
    gap = abs(hour[:, None] - hour)
    ok = (site[:, None] == site) & (abs((bear[:, None] - bear + 180) % 360 - 180) >= APART)
    clock = abs((hour[:, None] - hour + 12) % 24 - 12)
    show = lambda name, x: print(f"  {name:52s}" + (f"{x[0]:+.3f} ({x[1]:+.3f} to {x[2]:+.3f})  {x[4]} whales, {x[3]} station-days" if x else "too few"))
    print(f"{path}: {both.sum()} whales with depth and pace")
    show("a whale's pace and its own depth", like(pace, depth, np.eye(len(rows), dtype=bool), day))
    print(f"  own depth explains {1 - e.var() / pace[both].var():.1%} of the spread in pace")
    for label, h in (("same recording", None), ("0.2 to 1.5 hours", (.2, 1.5)), ("1.5 to 6 hours", (1.5, 6))):
        k = ok & ((file[:, None] == file) if h is None else (gap >= h[0]) & (gap <= h[1]))
        show(f"{label}: pace", like(pace, pace, k, day))
        show(f"{label}: pace, own depth taken out", like(left, left, k, day))
        show(f"{label}: depth", like(depth, depth, k, day))
    r = np.corrcoef(depth[both], pace[both])[0, 1] ** 2
    for true in (0.8, 0.6, 0.4):
        # with this share of the spread in depth true, depth explains r / true of the pace, and the shared depth of two whales accounts for this much of their likeness
        s = like(depth, depth, ok & (gap >= .2) & (gap <= 1.5), day)[0]
        print(f"  if {true:.0%} of the spread in measured depth is true, a shared depth accounts for {r * s / true ** 2:+.3f} of the likeness of pace at 0.2 to 1.5 hours")
    for m, name in ((pace, "pace"), (depth, "depth")):
        show(f"three days or more, same time of day: {name}", like(m, m, ok & (gap >= 72) & (clock <= 1), day))
        show(f"three days or more, other time of day: {name}", like(m, m, ok & (gap >= 72) & (clock > 3), day))
        show(f"three to ten days: {name}", like(m, m, ok & (gap >= 72) & (gap <= 240), day))


if __name__ == "__main__":
    main(sys.argv[1])
