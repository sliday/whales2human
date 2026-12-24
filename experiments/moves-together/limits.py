"""The course of whales 3 km apart or more, taken apart. Asked for in review, no vote.    python3 limits.py range-fix/test-whales.csv"""
import sys

import numpy as np

from reach import FAR, distance
from review import pairs, read


def likeness(p, w, day, root):
    n = np.bincount(day)[day] ** (root - 1.0)
    a, b = np.bincount(day, p * n, len(names)), np.bincount(day, w * n, len(names))
    r = np.random.default_rng(0).integers(len(names), size=(10000, len(names)))
    with np.errstate(all="ignore"):
        lo, hi = np.nanpercentile(a[r].sum(1) / b[r].sum(1), [1.25, 98.75])
    return f"{a.sum() / b.sum():+.2f} ({lo:+.2f} to {hi:+.2f})"


D = read(sys.argv[1])
names, day = np.unique(D["day"], return_inverse=True)
ok, gap = pairs(D, False)
angle, y = np.cos(np.radians(D["bear"][:, None] - D["bear"])), D["y"][0]
far = ok & (D["file"][:, None] == D["file"]) & np.tri(len(gap), k=-1, dtype=bool) & (distance(D) >= FAR) & np.isfinite(y)[None] & np.isfinite(y)[:, None]
heavy = np.isin([n[-8:] for n in names], ("20180911", "20181004"))[day]
print("course of whales 3 km apart or more, 97.5%")
for lab, m, root in (("as planned", far, .5), ("less than 90 degrees apart", far & (angle > 0), .5), ("90 degrees apart or more", far & (angle <= 0), .5),
                     ("without 11 September and 4 October 2018", far & ~heavy[None], .5), ("the same, every pair alike", far & ~heavy[None], 1), ("every day alike", far, 0)):
    i, j = np.nonzero(m)
    print(f"  {lab:40s} {likeness(y[i] * y[j] * angle[i, j], angle[i, j] ** 2, day[i], root)}   {len(i)} pairs on {len(set(day[i]))} days")
