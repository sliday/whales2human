"""Second program, no code shared. recount.py clall.txt S06   needs pandas
1 the planned question from the table alone: hunts by pandas groups, chance by drawing hunts one after another
2 without any click: whole dives from the pressure. A companion surfaces while the other, gone down 3 to 15 min apart, is still below"""
import sys

import numpy as np
import pandas as pd
from scipy.io import loadmat

PAIRS = [("sw14_106a", "sw14_106b", 12898, 30625, 32120), ("sw14_114a", "sw14_114b", 4286, 27988, 23360), ("sw15_100a", "sw15_100b", 2751, 20510, 33920)]
rng = np.random.default_rng(11)
table = pd.read_csv(sys.argv[1], sep=" ", usecols=["sss", "tag"])


def by_clicks(tag, off):
    s = table.loc[(table.tag == tag) & (table.sss <= off), "sss"].drop_duplicates().sort_values()
    g = s.groupby((s.diff() >= 480).cumsum()).agg(["first", "last"])
    m = loadmat(f"{sys.argv[2]}/{tag}prh10.mat")
    p, fs = m["p"].ravel(), m["fs"].item()
    deep = [np.median(p[int(a * fs):int(b * fs)]) if b - a > 300 else 0 for a, b in g.values]
    return g[(np.array(deep) >= 250) & (g["last"] + 480 <= off)].values


def by_pressure(tag, off):
    m = loadmat(f"{sys.argv[2]}/{tag}prh10.mat")
    fs = m["fs"].item()
    p = pd.Series(m["p"].ravel()[int(6 * fs):int(off * fs)][::int(fs)]).rolling(15, center=True, min_periods=1).median().values
    below = np.flatnonzero(np.diff(np.r_[0, (p > 20).astype(int), 0]))
    d = [(a + 6, b + 6) for a, b in zip(below[::2], below[1::2]) if p[a:b].max() > 250 and b < len(p)]
    return np.array(d, float)


def score(who, back):
    X = []
    for a, b, add, offa, offb in PAIRS:
        A, B = who(a, offa) / 60, (who(b, offb) + add) / 60
        X += [(A, B), (B, A)]

    def total(deal):
        out = []
        for L, C in X:
            l, c = L[:, 1] - L[:, 0], C[:, 1] - C[:, 0]
            if deal:
                l, c = shuffle(l, L[:, 0], back), shuffle(c, C[:, 0], back)
            for s, x in zip(L[:, 0], range(len(l))):
                for t, y in zip(C[:, 0], c):
                    if 3 <= abs(s - t) < 15 and 5 <= t + y - s < l[x]:
                        o = [v for k, v in enumerate(l) if k != x and v > t + y - s]
                        out += [l[x] - np.mean(o)] if o else []
        return out
    real, null = total(False), []
    for _ in range(4999):
        q = total(True)
        if q:
            null.append(np.mean(q))
    null = np.array(null)
    return f"{len(real)} cases {np.round(real, 1).tolist()}, mean {np.mean(real):+.2f}, by chance {null.mean():+.2f}, one-sided p {(1 + (null <= np.mean(real) + 1e-9).sum()) / (1 + len(null)):.4f}"


def shuffle(l, start, back):
    room = np.append(np.diff(start) - back, 1e9)
    while True:
        q = l[np.argsort(rng.random(len(l)))]
        if np.all((q <= room) | (l > room)):
            return q


print("1 hunts from the clicks:", score(by_clicks, 5))
print("2 dives from the pressure:", score(by_pressure, 0))
