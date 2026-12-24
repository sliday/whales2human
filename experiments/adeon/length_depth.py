"""Does the measured body length go with the depth of the whale? Blake Escarpment, 2018-2020. python3 length_depth.py length-development.csv pace-ranged-2018-2020.csv"""
import csv
import sys

import numpy as np

L = {(r["recording"], r["whale"]): np.log(float(r["spacing"])) for r in csv.DictReader(open(sys.argv[1])) if r["clear"] == "1"}
R = [(r["recording"], r["station_day"], float(r["depth"]), L[r["recording"], r["whale"]]) for r in csv.DictReader(open(sys.argv[2])) if (r["recording"], r["whale"]) in L and np.isfinite(float(r["depth"]))]
rec, day = (np.unique([r[k] for r in R], return_inverse=True)[1] for k in (0, 1))
z, x = (np.array([r[k] for r in R]) for k in (2, 3))


def r(z, x, k):
    return np.corrcoef(z[k], x[k])[0, 1]


def show(name, z, x, k):
    own = [np.flatnonzero((day == d) & k) for d in np.unique(day[k])]
    rng = np.random.default_rng(0)
    b = [r(z, x, np.concatenate([own[i] for i in rng.integers(len(own), size=len(own))])) for _ in range(2000)]
    print(f"{name:34s} r {r(z, x, k):+.2f} ({np.percentile(b, 2.5):+.2f} to {np.percentile(b, 97.5):+.2f}), {k.sum()} whales on {len(own)} days")


show("log spacing and depth", z, x, np.ones(len(z), bool))
n = np.bincount(rec)
mean = lambda v: (np.bincount(rec, v) / n)[rec]
show("the same within one recording", z - mean(z), x - mean(x), n[rec] > 1)
