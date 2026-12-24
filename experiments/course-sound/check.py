"""Second program for course_sound.py, without its code and without T-1614's. Usage: python3 -B experiments/course-sound/check.py S06_DIR

Course from the raw turned axes Aw and Mw, not from the published heading. One vector a minute by the clock of the first tag.
Chance: one companion of each pair is replaced by a tag of another date, moved to a random time. Ends as in #1953 and T-1632."""
import pathlib
import sys

import numpy as np
from scipy.io import loadmat

END = {"15_100a": 20510}
PAIRS = {"19 March": [("15_078a", "15_078b", 1224.3), ("15_078a", "15_078c", 2466.9), ("15_078b", "15_078c", 1242.6)],
         "31 March": [("15_090a", "15_090b", 1449.8)], "1 April": [("15_091a", "15_091b", 2000.2)], "10 April": [("15_100a", "15_100b", 2751.0)]}
WHO = {"15_078a": "Fork", "15_078b": "Nalgene", "15_078c": "Tweak", "15_090a": "Pinchy", "15_090b": "Fork", "15_091a": "TBB", "15_091b": "Sam", "15_100a": "Laius", "15_100b": "Soph",
       "14_106a": "Fruit", "14_114a": "Soph", "14_119a": "Sally"}


def track(tag):
    """per second: depth, and the direction of the body in the horizontal plane as a complex number (north + i east), by the cross products of gravity and field"""
    m = loadmat(next(pathlib.Path(sys.argv[1]).glob(f"sw{tag}prh*.mat")), variable_names=["Aw", "Mw", "p", "fs"])
    fs = int(m["fs"].item())
    n = len(m["p"]) // fs * fs
    down, field = (np.nan_to_num(m[k][:n]).reshape(-1, fs, 3).mean(1) for k in ("Aw", "Mw"))
    z = np.median(m["p"].ravel()[:n].reshape(-1, fs), 1)
    down = down / (np.linalg.norm(down, axis=1)[:, None] + 1e-9)
    east = np.cross(field, down)
    east /= np.linalg.norm(east, axis=1)[:, None] + 1e-9
    north = np.cross(down, east)
    v = north[:, 0] + 1j * east[:, 0]
    # a loose tag: from the last second below 100 m back, drop the part that rises evenly without a turn of the body
    last = np.flatnonzero(z > 100)[-1]
    k = last
    while k > 60 and z[k - 60] > z[k] + 5 and z[k - 60] - z[k] < 25 and np.abs(np.diff(np.unwrap(np.arctan2(down[k - 60:k, 1], down[k - 60:k, 2])))).max() < .35:
        k -= 60
    return z, v, min(k if last - k >= 180 else len(z), END.get(tag, 1e9))


tags = {t: track(t) for t in WHO}


def minutes(tag, start, size):
    """vectors of `size` whole minutes from second `start` of the record, nan where any second is above 100 m or the record is over"""
    z, v, end = tags[tag]
    out = np.full(size, np.nan, complex)
    for i in range(size):
        a = int(round(start)) + 60 * i
        if a >= 0 and a + 60 <= min(len(z), end) and z[a:a + 60].min() > 100:
            out[i] = v[a:a + 60].mean()
    return out


def agree(x, y):
    ok = np.isfinite(x) & np.isfinite(y)
    return ((x * y.conj()).real[ok].sum() / (abs(x) * abs(y))[ok].sum(), ok.sum()) if ok.sum() >= 30 else (np.nan, ok.sum())


size = 700
real = []
for date, pairs in PAIRS.items():
    r = [agree(minutes(a, 0, size), minutes(b, -late, size)) for a, b, late in pairs]
    real.append(np.mean([c for c, _ in r]))
    print(date + ": " + ", ".join(f"{WHO[a]} and {WHO[b]} {c:+.3f} ({n} min)" for (a, b, _), (c, n) in zip(pairs, r)))
rng = np.random.default_rng(7)
whole = {t: minutes(t, 0, size) for t in tags}


def stranger(a, b):
    """keep a or b, put a random tag of another date and another whale at a random time in place of its companion"""
    keep = (a, b)[rng.integers(2)]
    while True:
        other = list(WHO)[rng.integers(len(WHO))]
        if other[:6] != keep[:6] and WHO[other] != WHO[keep]:
            s = rng.integers(-500, 500)
            y = np.full(size, np.nan, complex)
            if s >= 0:
                y[s:] = whole[other][:size - s]
            else:
                y[:s] = whole[other][-s:]
            c = agree(whole[keep], y)[0]
            if np.isfinite(c):
                return c


null = np.array([np.mean([np.mean([stranger(a, b) for a, b, _ in pairs]) for pairs in PAIRS.values()]) for _ in range(4000)])
print(f"average of four dates {np.mean(real):+.3f}. Strangers {null.mean():+.3f}, 95% below {np.quantile(null, .95):+.3f}, p {(1 + np.sum(null >= np.mean(real))) / (1 + len(null)):.4f}")
