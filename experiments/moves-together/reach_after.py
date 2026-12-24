"""Checks made after the score of reach.py.    python3 reach_after.py [range-fix/]    the folder with the tables of the right range"""
import sys
import warnings

import numpy as np

import reach as R
from review import M, pairs, read

warnings.filterwarnings("ignore", "All-NaN")                             # a group without a pair


def join(paths):
    D = [read(p) for p in paths]
    n = [len(d["hour"]) for d in D]
    out = {k: (np.concatenate([d[k] for d in D], 1) if k == "y" else sum((d[k] for d in D), []) if k == "no" else np.concatenate([d[k] for d in D])) for k in D[0]}
    out["hour"] = out["hour"].astype(float)
    out["season"] = np.repeat(np.arange(len(D)), n)
    out["index"] = np.unique(out["day"], return_inverse=True)[1]
    return out


def show(name, D, near, far, q):
    a, b = R.products(D, near, q), R.products(D, far, q)
    x, y, z = R.interval([a, b])
    print(f"  {name:44s} near {x[0]:+.2f} ({x[1]:+.2f} to {x[2]:+.2f}) {a[2].sum()}/{(a[2] > 0).sum()}   far {y[0]:+.2f} ({y[1]:+.2f} to {y[2]:+.2f}) {b[2].sum()}/{(b[2] > 0).sum()}   near less far {z[0]:+.2f} ({z[1]:+.2f} to {z[2]:+.2f})")


FILES = [(sys.argv[1:] or [""])[0] + f for f in ("development-whales.csv", "test-whales.csv")]
test, both = join(FILES[1:]), join(FILES)
for q in (0, 3) if __name__ == "__main__" else ():
    print(M[q].upper(), "same recording, 95% intervals, pairs/station-days")
    for label, D in (("test seasons", test), ("all three seasons", both)):
        ok, gap = pairs(D, False)
        n = np.arange(len(gap))
        t = ok & (D["file"][:, None] == D["file"]) & (n[:, None] > n)
        d, angle = R.distance(D), abs((D["bear"][:, None] - D["bear"] + 180) % 360 - 180)
        near, far = t & (d < R.NEAR), t & (d >= R.FAR)
        show(label, D, near, far, q)
        show("  far if both ranges were a third too long", D, near, t & (d * 2 / 3 >= R.FAR), q)
        for lo, hi in ((15, 60), (60, 181)):
            show(f"  {lo} to {min(hi, 180)} degrees apart", D, near & (angle >= lo) & (angle < hi), far & (angle >= lo) & (angle < hi), q)
        ble = D["site"] == "ble"
        show("  without Blake Escarpment", D, near & ~ble, far & ~ble, q)
        y = D["y"][q]
        day = D["index"]
        low, high = [], []
        for k in np.unique(day):
            use = far & (day != k)[:, None]
            v = R.products(D, use, q)
            low.append(v[0].sum() / v[1].sum())
        print(f"  {'  far, without any one station-day':44s} {min(low):+.2f} to {max(low):+.2f}")
