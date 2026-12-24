"""Checks made after the test of wide-plan.md was scored.    python3 wide_after.py pace-stations.csv

Corrected on 2026-12-24: "one recording, so two whales for certain" holds every two rows of one recording, which may be one whale. See certain.py."""
import csv
import sys

import numpy as np

from wide import HOURS, blocks, interval, km, read

path = sys.argv[1]
site, hour, y = read(path, "test")
season = np.array([q["season"] for q in csv.DictReader(open(path)) if q["season"] != "2018-2019"])
gap, one, total = abs(hour[:, None] - hour), site[:, None] == site, int(hour.max() // 48) + 1
near = (gap >= HOURS[0]) & (gap < HOURS[1])


def show(name, keep=None, a=None, b=None, value=None):
    keep = np.ones(len(y), bool) if keep is None else keep
    k = near & keep[:, None] & keep
    v = y if value is None else value
    p, q = blocks(hour, v, k & (one if a is None else a), total), blocks(hour, v, k & (~one if b is None else b), total)
    r = interval([p, q])
    print(f"{name:58s}" + "  ".join("%s %+.2f (%+.2f to %+.2f)" % (n, *x) for n, x in zip(("same", "another", "difference"), r)) + f"  {p[2].sum()}/{(p[2] > 0).sum()} and {q[2].sum()}/{(q[2] > 0).sum()}")


show("as planned")
both = (near & one).any(1) & (near & ~one).any(1)
show("only whales with partners of both kinds", both)
for s in np.unique(season):
    show(s, season == s)
for s in np.unique(site):
    show("without " + s, site != s)
D = np.array([[km(a, b) if a != b else 0 for b in site] for a in np.unique(site)])
D = D[np.unique(site, return_inverse=True)[1]]
for lo, hi in ((90, 250), (250, 500), (500, 1000)):
    show(f"another station {lo} to {hi} km away", b=(D > lo) & (D <= hi))
print("ONE WHALE HEARD TWICE can make whales of one station alike, but not whales of two stations")
less = lambda p, q: "  ".join("%s %+.2f (%+.2f to %+.2f)" % (n, *x) for n, x in zip(("same", "another", "difference"), interval([p, q]))) + f"  {p[2].sum()}/{(p[2] > 0).sum()} and {q[2].sum()}/{(q[2] > 0).sum()}"
once = one & (gap < .02)
for name, a, b in (("one recording, so two whales for certain", once, ~one & (gap < 3)), ("the same without ble", once & (site != "ble") & (site != "ble")[:, None], ~one & (gap < 3)),
                   ("3 to 12 hours apart, both", one & (gap >= 3) & (gap < 12), ~one & (gap >= 3) & (gap < 12))):
    print(f"{name:58s}" + less(blocks(hour, y, a, total), blocks(hour, y, b, total)))
rng = np.random.default_rng(1)
print("PLANTED: a common part of all stations, drawn anew for every 12 hours, that carries a share of the spread")
twelve = (hour // 12).astype(int)
for share in (.1, .2, .3):
    x = [interval([blocks(hour, np.sqrt(1 - share) * y + np.sqrt(share) * rng.normal(size=twelve.max() + 1)[twelve], near & ~one, total)], 2000)[0] for _ in range(40)]
    print(f"  share {share:.1f}: another station {np.mean([v[0] for v in x]):+.2f} on average, interval above 0 in {np.mean([v[1] > 0 for v in x]):.0%} of 40 runs")
