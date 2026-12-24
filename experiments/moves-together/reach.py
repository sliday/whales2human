"""How far apart may two whales be and still be alike?    python3 reach.py whales.csv [--plant]

From the tables of hour.py. Two whales of one recording, heard at the same time (not_with holds the others), 15 degrees apart or more, so surely two. Likeness of course and click pace by the distance
between them: 0 no relation, 1 the same. Station-days are drawn with replacement, a day with n pairs has the weight root n.
--plant: the values are shuffled among the whales of the season and a shared part is given back only to whales within 1.5 km of each other."""
import sys

import numpy as np

from review import M, pairs, read

FAR, NEAR = 3.0, 1.5                                                         # km
BINS = ((0, 1.5), (1.5, 3), (3, 5), (5, 99))


def distance(D):
    a = np.radians(D["bear"])
    at = np.stack([D["far"] * np.cos(a), D["far"] * np.sin(a)], 1) / 1000
    return np.hypot(*(at[:, None] - at).transpose(2, 0, 1))


def products(D, use, q):
    """for every station-day: sum of the products and of their weights"""
    y = D["y"][q]
    i, j = np.nonzero(use & np.isfinite(y)[None] & np.isfinite(y)[:, None])
    c = np.cos(np.radians(D["bear"][i] - D["bear"][j])) if q == 0 else np.ones(len(i))
    days, all_days = D["index"][i], D["index"].max() + 1
    n = np.bincount(days, minlength=all_days)
    w = 1 / np.sqrt(np.maximum(n, 1))
    return w * np.bincount(days, y[i] * y[j] * c, all_days), w * np.bincount(days, c ** 2, all_days), n


def interval(parts, level=95, reps=10000):
    """likeness of each part and of the first less the second, from one draw of the days"""
    k = np.random.default_rng(0).integers(len(parts[0][0]), size=(reps, len(parts[0][0])))
    f = lambda i: [p[i].sum(-1) / np.where(s[i].sum(-1) > 0, s[i].sum(-1), np.nan) for p, s, _ in parts]
    x, r = f(np.arange(len(parts[0][0]))), f(k)
    if len(parts) > 1:
        x, r = [*x, x[0] - x[1]], [*r, r[0] - r[1]]
    return [(a, *np.nanpercentile(b, [50 - level / 2, 50 + level / 2])) for a, b in zip(x, r)]


def main(path, plant):
    D = read(path)
    D["index"] = np.unique(D["day"], return_inverse=True)[1]
    ok, gap = pairs(D, False)
    d, n = distance(D), np.arange(len(gap))
    together = ok & (D["file"][:, None] == D["file"]) & (n[:, None] > n)
    if plant:
        rng = np.random.default_rng(1)
        near = (D["file"][:, None] == D["file"]) & (d < NEAR)
        for q in (0, 3):
            y = D["y"][q]
            g = np.isfinite(y)
            y[g] = rng.permutation(y[g]) if q else rng.permutation(y[g]) * rng.choice((-1, 1), g.sum())
            s = np.array([rng.normal() if np.isfinite(v) else np.nan for v in y])
            y[:] = [np.sqrt(.6) * y[i] + np.sqrt(.4) * s[np.flatnonzero(near[i])[0]] if g[i] else np.nan for i in n]    # the first of the close ones leads
    for q in (0, 3):
        print(M[q].upper())
        near, far = (products(D, together & m, q) for m in (d < NEAR, d >= FAR))
        a, b, c = interval([near, far], 97.5)
        for name, v, p in (("closer than 1.5 km", a, near), ("3 km apart or more", b, far), ("near less far", c, None)):
            print(f"  {name:20s} {v[0]:+.2f} ({v[1]:+.2f} to {v[2]:+.2f}) 97.5%", f" {p[2].sum()} pairs, {(p[2] > 0).sum()} station-days" if p else "")
        print("  ->", "REACHES 3 km" if b[1] > 0 else "NOT SHOWN at 3 km", "·", "CLOSER IS MORE ALIKE" if c[1] > 0 else "FARTHER IS MORE ALIKE" if c[2] < 0 else "no difference shown")
        for name, m in (("same recording", together), ("0.2 to 1.5 hours", ok & (gap >= .2) & (gap <= 1.5)), ("three days or more", ok & (gap >= 72))):
            t = [products(D, m & (d >= lo) & (d < hi), q) for lo, hi in BINS]
            print(f"     {name:19s}", "  ".join(f"{lo}-{hi if hi < 99 else ''} km " + ("%+.2f (%+.2f to %+.2f)" % interval([p])[0] + f" {p[2].sum()}/{(p[2] > 0).sum()}" if (p[2] > 0).sum() > 4 else "few") for (lo, hi), p in zip(BINS, t)))


if __name__ == "__main__":
    main(sys.argv[1], "--plant" in sys.argv)
