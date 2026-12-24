"""Are whales of the same hours alike in click pace even at another station, 100 km away or more?    python3 wide.py pace-stations.csv development|test

Pace: logarithm, mean 0 and spread 1 within each deployment. Pairs: two whales of different recordings, at most 12 hours apart and at least 6 minutes,
at one station or at two. Likeness as in reach.py: 0 none, 1 the same. Blocks of two days are drawn with replacement, a block with n pairs has weight root n."""
import csv
import sys

import numpy as np

SITES = {"ble": (29.25115, -78.3504), "wil": (33.585, -76.4506), "sav": (32.04192, -77.3476), "chb": (32.07015, -78.374), "hat": (35.19968, -75.01983), "jax": (30.494, -80.00233), "vac": (37.24621, -74.51316)}
STEPS = ((.1, 3), (3, 12), (12, 36), (36, 96), (96, 240), (240, 720))
HOURS = (.1, 12)


def read(path, part):
    r = [q for q in csv.DictReader(open(path)) if (q["season"] == "2018-2019") == (part == "development")]
    site, unit = np.array([q["station"] for q in r]), np.array([q["station"] + q["recorder"] for q in r])
    hour, y = np.array([float(q["hour"]) for q in r]), np.array([float(q["log_pace"]) for q in r])
    for u in np.unique(unit):
        k = unit == u
        y[k] = (y[k] - y[k].mean()) / y[k].std()
    return site, hour, y


def blocks(hour, y, use, total):
    i, j = np.nonzero(np.triu(use | use.T, 1))
    d = (hour[i] // 48).astype(int)
    n = np.bincount(d, minlength=total)
    w = 1 / np.sqrt(np.maximum(n, 1))
    return w * np.bincount(d, y[i] * y[j], total), w * n, n


def interval(parts, reps=10000):
    k = np.random.default_rng(0).integers(len(parts[0][0]), size=(reps, len(parts[0][0])))
    f = lambda i: [p[i].sum(-1) / np.where(s[i].sum(-1) > 0, s[i].sum(-1), np.nan) for p, s, _ in parts]
    x, r = f(np.arange(len(k[0]))), f(k)
    if len(parts) > 1:
        x, r = [*x, x[0] - x[1]], [*r, r[0] - r[1]]
    return [(a, *np.nanpercentile(b, [2.5, 97.5])) for a, b in zip(x, r)]


def km(a, b):
    (p, q), (r, s) = (np.radians(SITES[x]) for x in (a, b))
    return 6371 * np.arccos(np.sin(p) * np.sin(r) + np.cos(p) * np.cos(r) * np.cos(q - s))


if __name__ == "__main__":
    site, hour, y = read(*sys.argv[1:3])
    gap, one, total = abs(hour[:, None] - hour), site[:, None] == site, int(hour.max() // 48) + 1
    names = np.unique(site)
    print(sys.argv[2], "·", ", ".join(f"{s} {np.sum(site == s)}" for s in names), "whales · stations", round(min(km(a, b) for a in names for b in names if a < b)), "km apart or more")
    near = (gap >= HOURS[0]) & (gap < HOURS[1])
    here, away = blocks(hour, y, near & one, total), blocks(hour, y, near & ~one, total)
    a, b, c = interval([here, away])
    for name, v, p in (("same station", a, here), ("another station", b, away), ("same less another", c, None)):
        print(f"  within 12 hours, {name:18s} {v[0]:+.2f} ({v[1]:+.2f} to {v[2]:+.2f})", f" {p[2].sum()} pairs, {(p[2] > 0).sum()} blocks of two days" if p else "")
    print("  ->", "LOCAL" if c[1] > 0 else "WIDE" if b[1] > 0 else "OPEN")
    for name, m in (("same station", one), ("another station", ~one)):
        print(f"  {name:16s}", "  ".join("%g-%g h %+.2f (%+.2f to %+.2f) %d/%d" % (lo, hi, *interval([p])[0], p[2].sum(), (p[2] > 0).sum()) for lo, hi in STEPS for p in [blocks(hour, y, m & (gap >= lo) & (gap < hi), total)]))
