"""Off Norway: does the turning follow the speed of swimming? See plan-2.md. Usage: speed.py S299R_Supplement_data.csv --planted | --real"""
import importlib.util
import pathlib
import sys

import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
rng = np.random.default_rng(4)
STEEP = 20  # degrees


def load():
    """rows of score.py, with the log speed of the train at the end: change of depth over its length and the sine of its mean pitch"""
    raw = pd.read_csv(sys.argv[1], low_memory=False)
    D = {}
    for tag, r in s.load().items():
        q = raw[(raw.ind == tag) & (raw.label == "RC")].drop_duplicates("sfromtot").set_index("sfromtot")
        t = q.index.values
        i = np.array([np.abs(t - h * 3600).argmin() for h in r[:, 5]])
        q = q.iloc[i]
        assert np.abs(q.index.values - r[:, 5] * 3600).max() < .01
        p = q.pitch_mean.values
        u = -(q.depth_last.values - q.depth_first.values) / q.duration.values / np.sin(p)
        k = (np.abs(p) > np.radians(STEEP)) & (u > .3) & (u < 5) & (q.duration.values >= 10)
        r = np.column_stack([r, np.where(k, np.log(np.where(k, u, 1)), np.nan), p])[k]
        n = [x for x in np.unique(r[:, 0]) if (r[:, 0] == x).sum() >= 4]
        r = r[np.isin(r[:, 0], n)]
        if len(r) >= 20:
            D[tag] = r
    return D


def fit(r, y=None):
    """slopes on the gap and on the speed in one fit, covariates of score.py and the mean pitch, its size and square taken out"""
    c = lambda v: v - np.array([v[r[:, 0] == k].mean() for k in np.unique(r[:, 0])])[np.searchsorted(np.unique(r[:, 0]), r[:, 0])]
    X = np.column_stack([c(v) for v in (r[:, 2], r[:, 10], r[:, 1], r[:, 4], r[:, 4] ** 2, r[:, 5], r[:, 8], r[:, 9], r[:, 11], np.abs(r[:, 11]), r[:, 11] ** 2)])
    return np.linalg.lstsq(X, c(r[:, 3] if y is None else y), rcond=None)[0][:2]


def made(D, e, trust, n=1000):
    """means over tags in made-up sets: turns of each dive moved round, a slope e on the true speed, of which the seen speed holds the share trust"""
    out = []
    for _ in range(n):
        b = []
        for r in D.values():
            u = r[:, 10] - r[:, 10].mean()
            true = trust * u + rng.normal(size=len(u)) * u.std() * np.sqrt(trust * (1 - trust))
            b.append(fit(r, s.moved(r) + e * true)[1])
        out.append(s.mean(D, b))
    return np.array(out)


def scatter(D):
    e = []
    for r in D.values():
        c = lambda v: v - np.array([v[r[:, 0] == k].mean() for k in np.unique(r[:, 0])])[np.searchsorted(np.unique(r[:, 0]), r[:, 0])]
        X = np.column_stack([c(v) for v in (r[:, 4], r[:, 11], np.abs(r[:, 11]), r[:, 11] ** 2)])
        e.append(c(r[:, 10]) - X @ np.linalg.lstsq(X, c(r[:, 10]), rcond=None)[0])
    return np.concatenate(e).std()


if __name__ == "__main__":
    D = load()
    n = sum(map(len, D.values()))
    print(f"{len(D)} tags on {len({t[:-1] for t in D})} dates, {n} trains, speed {np.exp(np.median(np.concatenate([r[:, 10] for r in D.values()]))):.2f} m/s, scatter within dives {100 * scatter(D):.0f}%")
    Z = {(e, k): made(D, e, k) for k in (1, .7) for e in (0, 1)}
    for k in (1, .7):
        low, high = np.quantile(Z[1, k], .025), np.quantile(Z[0, k], .975)
        print(f"trust of the speed {k}: a slope of 1 gives {Z[1, k].mean():+.2f} and falls below {low:+.2f} in 2.5%, a slope of 0 does so in {100 * np.mean(Z[0, k] < low):.0f}%; a slope of 0 goes above {high:+.2f} in 2.5%, a slope of 1 does so in {100 * np.mean(Z[1, k] > high):.0f}%")
    if "--real" in sys.argv:
        b = np.array([fit(r) for r in D.values()])
        m = s.mean(D, b[:, 1])
        for k in (1, .7):
            print(f"THE VOTE, slope of the turning on the speed {m:+.2f}, trust {k}: p {(1 + (Z[1, k] <= m).sum()) / 1001:.4f} if the turning follows the speed (slope 1), p {(1 + (Z[0, k] >= m).sum()) / 1001:.4f} if it does not (slope 0)")
        lo, hi = s.band(D, b[:, 0])
        print(f"beside it, on the gap {s.mean(D, b[:, 0]):+.2f} ({lo:+.2f} to {hi:+.2f}); on the speed above zero on {(b[:, 1] > 0).sum()} of {len(b)}: " + ", ".join(f"{t[2:]} {x:+.2f} ({len(r)})" for (t, r), x in zip(D.items(), b[:, 1])))
