"""What the difference between one station and two owes to the weight of a block. After review, no vote.
    python3 wide_weights.py pace-stations.csv gulf-known-pace.csv gulf-pace.csv"""
import csv
import sys

import numpy as np

import wide


def likeness(hour, y, use, root, total):
    i, j = np.nonzero(np.triu(use | use.T, 1))
    d = (hour[i] // 48).astype(int)
    n = np.bincount(d, minlength=total)
    w = np.maximum(n, 1) ** (root - 1.0)
    return w * np.bincount(d, y[i] * y[j], total), w * n, n


def table(site, hour, y, title):
    gap, one, total = abs(hour[:, None] - hour), site[:, None] == site, int(hour.max() // 48) + 1
    print(title)
    for lo, hi in ((.1, 12), (.1, 1), (1, 3), (3, 12)):
        near = (gap >= lo) & (gap < hi)
        for lab, root in (("root n", .5), ("every pair alike", 1), ("every block alike", 0)):
            parts = [likeness(hour, y, near & m, root, total) for m in (one, ~one)]
            v = wide.interval(parts)
            print(f"  {lo:g} to {hi:g} h  {lab:18s} same station {'%+.2f (%+.2f to %+.2f)' % v[0]}   another {'%+.2f (%+.2f to %+.2f)' % v[1]}   difference {'%+.2f (%+.2f to %+.2f)' % v[2]}   {parts[0][2].sum()} and {parts[1][2].sum()} pairs")


def gulf(known, new):
    """as in gulf_wide.py: whales of five new recorders with each other and with those of the older ones"""
    r = [(q, n) for n, path in enumerate((known, new)) for q in csv.DictReader(open(path)) if q["station_day"][:5] in ("aeon1", "aeon2", "aeon3", "aeon4", "aeon5")]
    site, fresh = np.array([q["station_day"][:5] for q, _ in r]), np.array([n for _, n in r]) == 1
    unit, hour = np.array([q["station_day"][:-8] + q["recording"].split(".")[0] for q, _ in r]), np.array([float(q["hour"]) for q, _ in r])
    y = np.array([np.log(float(q["pace"])) for q, _ in r])
    for u in np.unique(unit):
        y[unit == u] = (y[unit == u] - y[unit == u].mean()) / y[unit == u].std()
    gap, one, total, fresh = abs(hour[:, None] - hour), site[:, None] == site, int(hour.max() // 48) + 1, fresh[:, None] | fresh
    print("Inside the Gulf of Maine, one recording against another station")
    for lab, root in (("root n", .5), ("every pair alike", 1), ("every block alike", 0)):
        parts = [likeness(hour, y, fresh & k, root, total) for k in (one & (gap < .02), one & (gap >= .1) & (gap < 12), ~one & (gap < 12))]
        v, w = wide.interval([parts[0], parts[2]]), wide.interval([parts[1], parts[2]])
        f = "%+.2f (%+.2f to %+.2f)"
        print(f"  {lab:18s} one recording {f % v[0]}   same station {f % w[0]}   another {f % v[1]}   one recording less another {f % v[2]}   same less another {f % w[2]}")


table(*wide.read(sys.argv[1], "test"), "Off the coast, 2017-2018 and 2019-2020")
table(*wide.read(sys.argv[1], "development"), "Off the coast, 2018-2019")
gulf(*sys.argv[2:4])
