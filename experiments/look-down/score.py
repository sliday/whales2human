"""Off Norway: are the clicks further apart when the nose points down? See plan.md. Usage: score.py S299R_Supplement_data.csv --planted | --real"""
import itertools
import sys

import numpy as np
import pandas as pd

rng = np.random.default_rng(1)


def load():
    """tag: rows (dive, sine of the mean pitch, log gap, depth, place in the dive, chase after, chase before)"""
    d = pd.read_csv(sys.argv[1], low_memory=False)
    out = {}
    for tag, q in d.groupby("ind"):
        q = q.sort_values("sfromtot").reset_index(drop=True)
        t = q.sfromtot.values
        dive = np.cumsum(np.r_[0, np.diff(t) - q.duration.values[:-1] > 300])
        rows = []
        for k in np.unique(dive):
            i = np.flatnonzero(dive == k)
            top = np.nanmax(q.depth_last[i])
            deep = [j for j in i if q.depth_first[j] > .7 * top and q.depth_last[j] > .7 * top]
            if len(deep) < 2:
                continue
            a, b = t[deep[0]], t[deep[-1]]
            for j in deep:
                if q.label[j] == "RC" and q.ExposureType[j] == "BP" and q.ClickN[j] >= 8 and .25 < q.ICI_med[j] < 3 and np.isfinite(q.pitch_mean[j]):
                    rows.append((k, np.sin(q.pitch_mean[j]), np.log(q.ICI_med[j]), (q.depth_first[j] + q.depth_last[j]) / 2000, (t[j] - a) / max(b - a, 1), j + 1 < len(q) and q.label[j + 1] != "RC", j > 0 and q.label[j - 1] != "RC"))
        r = np.array(rows, float).reshape(-1, 7)
        n = [x for x in np.unique(r[:, 0]) if (r[:, 0] == x).sum() >= 5]
        r = r[np.isin(r[:, 0], n)]
        if len(r) >= 40:
            out[tag] = r
    return out


def fit(r, y=None):
    c = lambda v: v - np.array([v[r[:, 0] == k].mean() for k in np.unique(r[:, 0])])[np.searchsorted(np.unique(r[:, 0]), r[:, 0])]
    X = np.column_stack([c(v) for v in (r[:, 1], r[:, 3], r[:, 3] ** 2, r[:, 4], r[:, 4] ** 2, r[:, 5], r[:, 6])])
    return np.linalg.lstsq(X, c(r[:, 2] if y is None else y), rcond=None)[0][0]


def moved(r):
    y = r[:, 2].copy()
    for k in np.unique(r[:, 0]):
        i = np.flatnonzero(r[:, 0] == k)
        y[i] = np.roll(y[i], rng.integers(1, len(i)))
    return y


def dates(D, b):
    w, o = {}, {}
    for (t, r), x in zip(D.items(), b):
        w.setdefault(t[:-1], []).append((x, np.sqrt(len(r))))
    return np.array([np.average([x for x, _ in v], weights=[k for _, k in v]) for v in w.values()])


if __name__ == "__main__":
    D = load()
    a = np.concatenate(list(D.values()))
    print(f"{len(D)} tags on {len({t[:-1] for t in D})} dates, {len(a)} trains at the bottom; gap {np.exp(np.median(a[:, 2])):.2f} s, pitch from {np.degrees(np.arcsin(np.quantile(a[:, 1], .1))):.0f} to {np.degrees(np.arcsin(np.quantile(a[:, 1], .9))):.0f} degrees in 80% of them")
    if "--planted" in sys.argv:
        z = np.array([dates(D, [fit(r, moved(r)) for r in D.values()]).mean() for _ in range(500)])
        for e in (0, -.03, -.05, -.09):
            v = [dates(D, [fit(r, moved(r) + e * r[:, 1]) for r in D.values()]).mean() for _ in range(300)]
            print(f"gap {100 * e:.0f}% from level to straight up: found below {100 * np.quantile(z, .025):+.1f}% in {100 * np.mean(np.array(v) < np.quantile(z, .025)):.0f}%")
    if "--real" in sys.argv:
        b = np.array([fit(r) for r in D.values()])
        m = dates(D, b)
        z = np.array([dates(D, [fit(r, moved(r)) for r in D.values()]).mean() for _ in range(2000)])
        f = np.array(list(itertools.product((1, -1), repeat=len(m)))) @ m
        k = [m[rng.integers(len(m), size=len(m))].mean() for _ in range(4000)]
        print(f"THE VOTE: from level to straight up the gap changes by {100 * m.mean():+.1f}% (95% over dates {100 * np.quantile(k, .025):+.1f} to {100 * np.quantile(k, .975):+.1f}), below zero on {(b < 0).sum()} of {len(b)} tags and {(m < 0).sum()} of {len(m)} dates; one-sided p {(1 + (z <= m.mean()).sum()) / 2001:.4f} with gaps moved round, {np.mean(f <= m.sum() + 1e-12):.4f} by sign flips over dates")
        print("   " + ", ".join(f"{t[2:]} {100 * x:+.0f} ({len(r)})" for (t, r), x in zip(D.items(), b)))
        for w, u in (("nose down 20 degrees or more", lambda s: s < -.34), ("within 20 degrees of level", lambda s: abs(s) <= .34), ("nose up 20 degrees or more", lambda s: s > .34)):
            g = [np.median([r[i, 2] - r[r[:, 0] == r[i, 0], 2].mean() for i in np.flatnonzero(u(r[:, 1]))]) for r in D.values() if u(r[:, 1]).sum() >= 5]
            print(f"   {w}: gap {100 * np.mean(g):+.1f}% against the mean of the dive ({len(g)} tags)")
