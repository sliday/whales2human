"""Asked for in review of #2097.    python3 review.py        from development-whales.csv and test-whales.csv

1. A forecast that looks only back. A whale's course, depth, vertical speed and pace are foretold from whales heard 0.2 to 1.5 hours EARLIER at the
   same site, 15 degrees apart or more. The one weight for each measure is fitted on 2018-2019 and used unchanged on the two other seasons.
   The rival foretells the usual value of the site.
2. The same recording against partners 0.2 to 0.5, 0.5 to 1 and 1 to 1.5 hours away, mean of the four measures, station-days drawn jointly.
"Another whale" leaves out partners that one whale could reach at 2 m/s."""
import csv

import numpy as np

from moves import APART

M = ("course", "depth", "vertical_speed", "pace")


def read(path):
    r = list(csv.DictReader(open(path)))
    x = lambda k: np.array([float(q[k] or "nan") for q in r])
    t = lambda k: np.array([q[k] for q in r])
    return dict(y=np.stack([x(k) for k in M]), hour=x("hour"), bear=x("bearing"), far=x("range"), n=x("whales"), site=t("station"), day=t("station_day"), file=t("recording"),
                whale=x("whale").astype(int), no=[[int(j) for j in q["not_with"].split()] for q in r])


def pairs(D, other):
    """n x n: allowed at all, hours from the partner to the whale (positive if the partner came first)"""
    a = np.radians(D["bear"])
    at = np.stack([D["far"] * np.cos(a), D["far"] * np.sin(a)], 1)
    gap = D["hour"][:, None] - D["hour"]
    ok = (D["site"][:, None] == D["site"]) & (abs((D["bear"][:, None] - D["bear"] + 180) % 360 - 180) >= APART)
    if other:
        ok &= np.hypot(*(at[:, None] - at).transpose(2, 0, 1)) >= 7200 * np.maximum(abs(gap), 1 / 3)
    for i, no in enumerate(D["no"]):
        if no:
            ok[i, (D["file"] == D["file"][i]) & np.isin(D["whale"], no)] = False
    return ok, gap


def foretold(D, use, q):
    """mean of the partners' values, turned to the line of sight of the whale for course, and how much of it can be seen"""
    y = D["y"][q]
    k = use & np.isfinite(y)[None] & np.isfinite(y)[:, None]
    n = np.flatnonzero(k.any(1))
    c = np.cos(np.radians(D["bear"][:, None] - D["bear"])) if q == 0 else np.ones(k.shape)
    f = np.array([(y[k[i]] * c[i, k[i]]).mean() for i in n])
    return n, f, y[n]


def forecast(dev, test, other):
    print("whales that are too far away to be the same one" if other else "all partners")
    rng = np.random.default_rng(0)
    for q, name in enumerate(M):
        out = []
        for D in (dev, test):
            ok, gap = pairs(D, other)
            out.append((D, *foretold(D, ok & (gap >= .2) & (gap <= 1.5), q)))
        _, _, f, y = out[0]
        w = (f * y).sum() / (f * f).sum()
        D, n, f, y = out[1]
        day = np.unique(D["day"][n], return_inverse=True)[1]
        a, b = np.bincount(day, y ** 2), np.bincount(day, (y - w * f) ** 2)
        i = rng.integers(len(a), size=(10000, len(a)))
        lo, hi = np.percentile(1 - b[i].sum(1) / a[i].sum(1), [2.5, 97.5])
        print(f"  {name:15s} weight {w:.2f}  squared error {b.sum() / a.sum() - 1:+.1%} ({-hi:+.1%} to {-lo:+.1%})  {len(n)} whales, {len(a)} station-days, lower on {np.mean(b < a):.0%}")


STEPS = (("same recording", None), ("0.2 to 0.5 h", (.2, .5)), ("0.5 to 1 h", (.5, 1)), ("1 to 1.5 h", (1, 1.5)), ("0.2 to 1.5 h", (.2, 1.5)))


def together(sets, label, other):
    """likeness of each measure for each station-day, then one draw of the days for all"""
    N, L, days = {}, {}, set()
    for D in sets:
        ok, gap = pairs(D, other)
        ok &= (D["n"][:, None] > 1) & (D["n"] > 1)
        c = np.cos(np.radians(D["bear"][:, None] - D["bear"]))
        same = D["file"][:, None] == D["file"]
        for s, h in STEPS:
            use = ok & (same if h is None else (abs(gap) >= h[0]) & (abs(gap) <= h[1]))
            for q in range(4):
                y = D["y"][q]
                k = use & np.isfinite(y)[None] & np.isfinite(y)[:, None]
                for d in np.unique(D["day"]):
                    i = [j for j in np.flatnonzero(D["day"] == d) if k[j].any()]
                    if i:
                        e = c if q == 0 else np.ones_like(c)
                        w = 1 / np.sqrt(len(i))
                        N[s, q, d] = w * sum((y[j] * y[k[j]] * e[j, k[j]]).mean() for j in i)
                        L[s, q, d] = w * sum((e[j, k[j]] ** 2).mean() for j in i)
                        days.add(d)
    days = sorted(days)
    T = {s: np.array([[(N.get((s, q, d), 0), L.get((s, q, d), 0)) for d in days] for q in range(4)]) for s, _ in STEPS}
    rng = np.random.default_rng(0)
    i = np.r_[[np.arange(len(days))], rng.integers(len(days), size=(10000, len(days)))]
    with np.errstate(all="ignore"):
        R = {s: (T[s][:, i, 0].sum(2) / T[s][:, i, 1].sum(2)).mean(0) for s in T}
    show = lambda v: f"{v[0]:+.2f} ({np.nanpercentile(v[1:], 2.5):+.2f} to {np.nanpercentile(v[1:], 97.5):+.2f})" if np.isfinite(v[0]) else "too few"
    print(f"{label}, {'another whale' if other else 'all partners'}: " + "; ".join(f"{s} {show(R[s])}" for s, _ in STEPS))
    for s in ("0.2 to 0.5 h", "0.2 to 1.5 h"):
        print(f"    same recording less {s}: {show(R['same recording'] - R[s])}")


if __name__ == "__main__":
    np.seterr(all="ignore")
    dev, test = read("development-whales.csv"), read("test-whales.csv")
    print("1. FORECAST FROM EARLIER WHALES, fitted on 2018-2019, scored on 2017-2018 and 2019-2020")
    forecast(dev, test, False)
    forecast(dev, test, True)
    print("2. MEAN OF THE FOUR MEASURES")
    for other in (False, True):
        together([test], "2017-2018 and 2019-2020", other)
        together([dev], "2018-2019", other)
        together([dev, test], "all seasons", other)
