"""After the score: attempts to break it. Usage: attack.py S299R_Supplement_data.csv"""
import importlib.util
import pathlib
import sys

import numpy as np
import pandas as pd

here = pathlib.Path(__file__).with_name("score.py")
spec = importlib.util.spec_from_file_location("score", here)
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
D = s.load()
# place of each train in its dive: depth as a share of the greatest depth of the dive, trains before it
raw = pd.read_csv(sys.argv[1], low_memory=False)
for tag, r in list(D.items()):
    q = raw[raw.ind == tag].sort_values("sfromtot").reset_index(drop=True)
    t = q.sfromtot.values
    dive = np.cumsum(np.r_[0, np.diff(t) - q.duration.values[:-1] > 300])
    top = pd.Series(q.depth_last.fillna(q.depth_first)).groupby(dive).max()
    end = pd.Series(t).groupby(dive).max()
    start = pd.Series(t).groupby(dive).min()
    D[tag] = np.column_stack([r, r[:, 4] * 1000 / top.loc[r[:, 0]].values, (r[:, 5] * 3600 - start.loc[r[:, 0]].values) / (end - start).loc[r[:, 0]].values])


def say(word, E, fit=s.fit, least=25, n=1000):
    F = {}
    for t, r in E.items():
        k = [x for x in np.unique(r[:, 0]) if (r[:, 0] == x).sum() >= 4]
        r = r[np.isin(r[:, 0], k)]
        if len(r) >= least:
            F[t] = r
    b = [fit(r) for r in F.values()]
    m = s.mean(F, b)
    z = np.array([s.mean(F, [fit(r, y=s.moved(r)) for r in F.values()]) for _ in range(n)])
    lo, hi = s.band(F, b)
    print(f"{word}: {len(F)} tags, {sum(map(len, F.values()))} trains, {m:+.2f} ({lo:+.2f} to {hi:+.2f}), below zero on {sum(x < 0 for x in b)}, one-sided p {(1 + (z <= m).sum()) / (n + 1):.4f}", flush=True)


def keep(f):
    return {t: r[f(r)] for t, r in D.items()}


def rich(r, buzz=True, y=None):
    """place in the dive, its square and cube, time between squared, depth squared and cubed taken out as well"""
    c = lambda v: v - np.array([v[r[:, 0] == k].mean() for k in np.unique(r[:, 0])])[np.searchsorted(np.unique(r[:, 0]), r[:, 0])]
    u = r[:, 11]
    X = np.column_stack([c(v) for v in (r[:, 2], r[:, 1], r[:, 1] ** 2, r[:, 4], r[:, 4] ** 2, r[:, 4] ** 3, u, u ** 2, u ** 3, r[:, 6], r[:, 7], r[:, 7] ** 2, r[:, 8], r[:, 9], r[:, 10])])
    return np.linalg.lstsq(X, c(r[:, 3] if y is None else y), rcond=None)[0][0]


say("as scored", D)
say("bottom alone, deeper than 70% of the dive", keep(lambda r: r[:, 10] > .7))
say("bottom alone, and pitch under 30 degrees", keep(lambda r: (r[:, 10] > .7) & (r[:, 7] < .52)))
say("the first and the last tenth of the dive left out", keep(lambda r: (r[:, 11] > .1) & (r[:, 11] < .9)))
say("place in the dive, depth and time between taken out as curves", D, rich)
say("the same, bottom alone", keep(lambda r: r[:, 10] > .7), rich)
say("no chase right before or after", keep(lambda r: (r[:, 8] == 0) & (r[:, 9] == 0)))
say("gaps under 1.2 s", keep(lambda r: r[:, 2] < np.log(1.2)))
say("below 400 m", keep(lambda r: r[:, 4] > .4))
say("above 400 m", keep(lambda r: r[:, 4] <= .4))
for a in (1, 10):
    say(f"turn + {a} degrees in place of 3", {t: np.column_stack([r[:, :3], np.log(np.exp(r[:, 3]) - 3 + a), r[:, 4:]]) for t, r in D.items()})
