"""Two blue whales, one lunge: companions against neighbours. See plan.md.

Usage: python3 -I experiments/lunge-together/score.py DIR --planted | --pair | --neighbours | --windows      (NumPy, SciPy, pandas)
DIR holds "<tag> lunges.mat" and "<tag>-GPS.csv" of the archive.
"""
import pathlib
import sys

import numpy as np
import pandas as pd
import scipy.io

D = pathlib.Path(sys.argv[1])
PAIR = ("Bm190916-TDR14", "Bm190916-TDR15", .5)
NEIGHBOURS = [("Bm160716-A20", "Bm160717-A21", .5), ("Bm200916-TDR15", "Bm200916-TDR18", 2)]
WIDE, LAGS = 5, np.arange(-60, 61)  # s
rng = np.random.default_rng(1)


def load(name):
    g = pd.read_csv(D / f"{name}-GPS.csv")
    t = (pd.to_datetime(g.DateTimeUTC) - pd.Timestamp("1970-01-01")).dt.total_seconds().to_numpy()
    lunge = np.sort((scipy.io.loadmat(D / f"{name} lunges.mat")["LungeDN"].ravel() - 719529) * 86400 + 7 * 3600)
    return t, g.Lat.to_numpy(), g.Long.to_numpy(), lunge


def near(a, b, km):
    """Minutes in which both have positions less than 2 h apart and are less than `km` from each other: first minute and a mask."""
    lo, hi = max(a[0][0], b[0][0]), min(a[0][-1], b[0][-1])
    T = np.arange(lo, hi, 60.)
    ok, at = np.ones(len(T), bool), []
    for t, la, lon, _ in (a, b):
        i = np.clip(np.searchsorted(t, T), 1, len(t) - 1)
        ok &= t[i] - t[i - 1] < 7200
        at.append((np.interp(T, t, la), np.interp(T, t, lon)))
    d = np.hypot(at[0][0] - at[1][0], (at[0][1] - at[1][1]) * np.cos(np.radians(at[0][0]))) * 111.2
    return lo, ok & (d < km)


def inside(x, lo, mask):
    i = ((x - lo) // 60).astype(int)
    ok = (i >= 0) & (i < len(mask))
    return x[ok][mask[i[ok]]]


def together(x, y):
    """Largest share of the lunges x with a lunge y at the same lag, give or take 5 s, over lags of a minute either way."""
    i = np.searchsorted(y, x)
    d = np.concatenate([(x - y[np.clip(i + k, 0, len(y) - 1)]) for k in (-2, -1, 0, 1)]).reshape(4, -1)
    hit = [(np.abs(d - h) <= WIDE).any(0).mean() for h in LAGS]
    return max(hit), LAGS[int(np.argmax(hit))]


def test(x, y, n=2000):
    """x: lunges of the whale with fewer lunges while near. y: all lunges of the other."""
    real, lag = together(x, y)
    null = np.array([together(x, y + rng.choice([-1, 1]) * rng.uniform(180, 1800))[0] for _ in range(n)])
    return real, lag, null.mean(), (1 + np.sum(null >= real)) / (n + 1)


def one(a, b, km):
    A, B = load(a), load(b)
    lo, mask = near(A, B, km)
    x, y = inside(A[3], lo, mask), inside(B[3], lo, mask)
    return (x, B[3], len(y), mask.sum() / 60) if len(x) <= len(y) else (y, A[3], len(x), mask.sum() / 60)


if __name__ == "__main__":
    if "--planted" in sys.argv:  # one train moved by 40 minutes, then a share of the lunges set 3 s behind a lunge of the other
        for a, b, km in NEIGHBOURS:
            x, y, _, _ = one(a, b, km)
            for share in (0, .05, .1, .15, .2, .3):
                hit = 0
                for _ in range(40):
                    z = x + rng.choice([-1, 1]) * rng.uniform(2400, 3600)
                    m = rng.random(len(z)) < share
                    z[m] = y[np.clip(np.searchsorted(y, z[m]), 0, len(y) - 1)] + 3 + rng.normal(0, 2, m.sum())
                    hit += test(np.sort(z), y, 150)[3] < .02
                print(f"{a} and {b}, {len(x)} lunges: {100 * share:.0f}% made in step are found in {100 * hit / 40:.0f}% of sets", flush=True)
    if "--windows" in sys.argv:  # starts of windows of 2 h in which the first neighbours are within .5 km for more than half of the time
        lo, mask = near(load(NEIGHBOURS[0][0]), load(NEIGHBOURS[0][1]), .5)
        print(*[lo - 7 * 3600 + 60 * i for i in range(0, len(mask) - 120, 120) if mask[i:i + 120].mean() > .5], sep="\n")
    for word, w in (("--pair", [PAIR]), ("--neighbours", NEIGHBOURS)):
        if word in sys.argv:
            for a, b, km in w:
                x, y, m, hours = one(a, b, km)
                r, lag, null, p = test(x, y)
                print(f"{a} and {b}, {hours:.1f} h within {km} km, {len(x)} and {m} lunges: {100 * r:.0f}% in step at a lag of {lag} s, by chance {100 * null:.0f}%, p {p:.4f}")
