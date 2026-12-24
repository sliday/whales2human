"""Is the shared depth of discoveries/shared-depth.md only a matter of place?    python3 place.py

Both whales of a real pair are replaced by whales of two other days that were at the same places: range within 15% and bearing within 20 degrees.
Depth is measured with the direction, so an error of the array would give whales of one place the same wrong depth. Made after the scores."""
import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
SEASONS = (("2017-2018", "season-minutes.csv", "season-pairs.csv"), ("2018-2019", "first-minutes.csv", "first-pairs.csv"), ("2019-2020", "vertical-minutes.csv", "heading-pairs.csv"))
NEAR, ANGLE, LEAST = .15, 20, 5


def line(day, v):
    u, g = np.unique(day, return_inverse=True)
    p, c = np.bincount(g, v), np.bincount(g)
    k = np.random.default_rng(0).integers(len(u), size=(5000, len(u)))
    return "%+.2f (%+.2f to %+.2f)" % (p.sum() / c.sum(), *np.percentile(p[k].sum(1) / c[k].sum(1), [2.5, 97.5]))


where = {(r["recording"], r["whale"]): (float(r["bearing"]), r["station"]) for f in ("development-whales.csv", "test-whales.csv") for r in csv.DictReader(open(HERE / f))}
for season, minutes, pairs in SEASONS:
    Z = {}
    for r in csv.DictReader(open(HERE.parent / "adeon" / minutes)):
        b, s = where[r["recording"], r["whale"]]
        Z.setdefault((r["recording"], r["whale"]), dict(day=r["station_day"], site=s, b=b, r=float(r["range"]), z={}))["z"][int(r["minute"])] = float(r["depth"])
    site, day, far, bear, z = (np.array(c) for c in zip(*[(w["site"], w["day"], w["r"], w["b"], v) for w in Z.values() for v in w["z"].values()]))
    m = {s: (z[site == s].mean(), z[site == s].std()) for s in set(site)}
    z = np.array([(v - m[s][0]) / m[s][1] for v, s in zip(z, site)])
    out = []
    for r in csv.DictReader(open(HERE.parent / "adeon" / pairs)):
        a, b = (Z.get((r["recording"], r[k])) for k in ("whale_a", "whale_b"))
        both = sorted(set(a["z"]) & set(b["z"])) if a and b else []
        if not both:
            continue
        got = []
        for w in (a, b):
            got.append((site == w["site"]) & (day != w["day"]) & (abs(np.log(far / w["r"])) < NEAR) & (abs((bear - w["b"] + 180) % 360 - 180) < ANGLE))
        if min(g.sum() for g in got) < LEAST:
            continue
        s, n = z[got[0]].sum() * z[got[1]].sum(), got[0].sum() * got[1].sum()
        for d in set(day[got[0]]):                                        # the two strangers come from two days
            x, y = got[0] & (day == d), got[1] & (day == d)
            s, n = s - z[x].sum() * z[y].sum(), n - x.sum() * y.sum()
        mu, sd = m[a["site"]]
        out += [(a["day"], (a["z"][t] - mu) * (b["z"][t] - mu) / sd ** 2, s / n) for t in both if n]
    d, v = np.array([o[0] for o in out]), np.array([o[1:] for o in out], float)
    print(f"{season}: {len(v)} pair-minutes, {len(set(d))} station-days | real pairs {line(d, v[:, 0])} | strangers at the same places {line(d, v[:, 1])} | real less strangers {line(d, v[:, 0] - v[:, 1])}")
