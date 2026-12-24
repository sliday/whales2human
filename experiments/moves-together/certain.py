"""Second and third plan again with pairs that are two whales for certain. After review by @DenisSergeevitch, no vote.

    python3 certain.py ../adeon gulf-known-pace.csv gulf-pace.csv

wide_after.py and gulf_wide.py called every two rows of one recording "two whales for certain". A whale that pauses gives two rows, one after the other.
Here a pair counts as two whales if they are heard at the same time for two minutes and 12 degrees apart, the rule of ../adeon/pace.py.
The first line of each block is the score as published, the third holds what the rule leaves out."""
import csv
import sys

import numpy as np

import wide

GULF = ("aeon1", "aeon2", "aeon3", "aeon4", "aeon5")
COAST = ("pace-test-ble", "pace-test-other", "pace-test-third", "pace-development", "pace-late")
KEPT = ("bleAMAR384", "savAMAR509", "wilAMAR504")      # 2018-2019, where the second plan was made
WEIGHTS = (("root n, as planned", .5), ("every pair alike", 1.), ("every block alike", 0.))


def likeness(hour, y, use, root, total):
    i, j = np.nonzero(np.triu(use | use.T, 1))
    d = (hour[i] // 48).astype(int)
    n = np.bincount(d, minlength=total)
    w = np.maximum(n, 1) ** (root - 1.0)
    return w * np.bincount(d, y[i] * y[j], total), w * n, n


def table(rows, fresh, far, since, title):
    """rows: dicts of the pace tables. fresh: which count at all. far: hours between whales of two stations. since: hours from 1970 to the zero of the table, as in stations.py"""
    site = np.array([q["station_day"][:-8].split("-")[0] for q in rows])
    unit, rec = np.array([q["station_day"][:-8] + q["recording"].split(".")[0] for q in rows]), np.array([q["recording"] for q in rows])
    hour, y, a, b, az = (np.array([float(q[k]) for q in rows]) for k in ("hour", "pace", "start", "end", "bearing"))
    y = np.log(y)
    for u in np.unique(unit):
        y[unit == u] = (y[unit == u] - y[unit == u].mean()) / y[unit == u].std()
    hour, total = hour + since, int((hour.max() + since) // 48) + 1
    new = fresh[:, None] | fresh
    one = (rec[:, None] == rec) & (site[:, None] == site) & new
    together = np.minimum(b[:, None], b) - np.maximum(a[:, None], a)
    apart = abs((az[:, None] - az + 180) % 360 - 180)
    sure = one & (together >= 120) & (apart >= 12)
    away = (site[:, None] != site) & (abs(hour[:, None] - hour) < far) & new
    print(title)
    up = np.triu(one, 1)
    print(f"  pairs of one recording {up.sum()}, never heard at the same time {(up & (together <= 0)).sum()}, of these less than 12 degrees apart {(up & (together <= 0) & (apart < 12)).sum()}")
    for name, k in (("every two rows, as published", one), ("two whales for certain", sure), ("the pairs left out", one & ~sure), ("never at once, less than 12 degrees", one & (together <= 0) & (apart < 12))):
        for lab, root in WEIGHTS if k is one or k is sure else WEIGHTS[:1]:
            p, q = likeness(hour, y, k, root, total), likeness(hour, y, away, root, total)
            v = wide.interval([p, q])
            worth = p[1].sum() ** 2 / (p[1] ** 2).sum()
            f = "%+.2f (%+.2f to %+.2f)"
            print(f"  {name:36s} {lab:19s} {f % v[0]}   another station {f % v[1]}   difference {f % v[2]}   {p[2].sum()} pairs, {(p[2] > 0).sum()} blocks worth {worth:.0f}")


if __name__ == "__main__":
    folder, known, new = sys.argv[1:4]
    rows = [q for n in COAST for q in csv.DictReader(open(f"{folder}/{n}.csv"))]
    rows = [q for q in rows if q["station_day"][:-8] + q["recording"].split(".")[0] not in KEPT]
    table(rows, np.ones(len(rows), bool), 3, 412008, "Off the coast, 2017-2018 and 2019-2020, another station at most 3 hours apart")
    old, young = ([q for q in csv.DictReader(open(p)) if q["station_day"][:5] in GULF] for p in (known, new))
    table(old + young, np.arange(len(old) + len(young)) >= len(old), 12, 0, "Inside the Gulf of Maine, 2022 to 2025, another station at most 12 hours apart")
