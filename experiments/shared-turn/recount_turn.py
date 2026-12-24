"""Second program for shared_turn.py, sharing no code with it. Chance: the other whale's news of another hour, moved round within its own track. recount_turn.py gps.csv"""
import itertools
import sys

import numpy as np
import pandas as pd

ID = "individual-local-identifier"
d = pd.read_csv(sys.argv[1], dtype={ID: str})
d = d[(d["manually-marked-outlier"].astype(str).str.lower() != "true") & d["location-lat"].notna() & (d["gps:satellite-count"] >= 5)].copy()
d["h"] = (pd.to_datetime(d["timestamp"]) - pd.Timestamp("2007-01-01")).dt.total_seconds() / 3600
d["x"], d["y"] = (d["location-long"] + 111.5) * 111.195 * np.cos(np.radians(27.5)), (d["location-lat"] - 27.5) * 111.195
pos = {}
for k, g in d.sort_values("h").groupby(ID):
    g = g[["h", "x", "y"]].drop_duplicates("h").to_numpy()
    while len(g) > 2:
        s = np.linalg.norm(np.diff(g[:, 1:], axis=0), axis=1) / np.maximum(np.diff(g[:, 0]), .1)
        b = [i for i in range(1, len(g) - 1) if s[i - 1] > 15 and s[i] > 15]
        if not b:
            break
        g = np.delete(g, b[0], axis=0)
    hours = np.arange(np.ceil(g[0, 0]), g[-1, 0])
    p = np.array([np.interp(hours, g[:, 0], g[:, c]) for c in (1, 2)]).T
    j = np.clip(np.searchsorted(g[:, 0], hours), 1, len(g) - 1)
    p[g[j, 0] - g[j - 1, 0] > 1.5] = np.nan
    pos[k] = pd.DataFrame(p, index=hours.astype(int), columns=["x", "y"])
f = {k: (p.shift(-1) - p, p - p.shift(1), (p - p.shift(3)) / 3) for k, p in pos.items()}
Y, A, B = (np.concatenate([v[i].to_numpy().ravel() for v in f.values()]) for i in range(3))
ok = np.isfinite(Y + A + B)
w = np.linalg.lstsq(np.c_[A, B][ok], Y[ok], rcond=None)[0]
news = {k: (y - w[0] * a - w[1] * b).dropna() for k, (y, a, b) in f.items()}
P = []
for a, b in itertools.combinations(news, 2):
    i = news[a].index.intersection(news[b].index)
    near = i[np.hypot(*(pos[a].loc[i] - pos[b].loc[i]).to_numpy().T) < 5] if len(i) else i
    if len(near):
        P.append((news[a].loc[near].to_numpy(), news[b], near))


def r(Q):
    a, b = np.concatenate([q[0] for q in Q]), np.concatenate([q[1] for q in Q])
    return (a * b).sum() / np.sqrt((a ** 2).sum() * (b ** 2).sum())


real = r([(a, b.loc[i].to_numpy()) for a, b, i in P])
rng, null = np.random.default_rng(3), []
for _ in range(2000):
    Q = []
    for a, b, i in P:
        v = b.to_numpy()
        at = np.searchsorted(b.index.to_numpy(), i)
        Q.append((a, v[(at + rng.integers(4, max(5, len(v) - 3))) % len(v)]))
    null.append(r(Q))
null = np.array(null)
print(f"{sum(len(a) for a, _, _ in P)} pair-hours, agreement {real:+.3f}; with the companion's news of other hours {null.mean():+.3f} (to {np.percentile(null, 95):+.3f}), p {(1 + (null >= real).sum()) / 2001:.4f}")
