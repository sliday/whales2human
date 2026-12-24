"""Does a searching sperm whale click at another pace when it is belly up, or on one side? See plan.md.

Usage: python3 -I score.py clall.txt S06_DIR S06_NEW_DIR --count | --planted | --real      (NumPy, pandas, SciPy)
"""
import glob
import re
import sys

import numpy as np
import pandas as pd
import scipy.io
import scipy.signal as sg

rng = np.random.default_rng(1)
WIN = 10  # s


def load():
    """tag: rows (dive, place in the bottom part, depth, tilt of the nose, back up, right side up, log median gap)"""
    clicks = {k: np.sort(v.sss.values) for k, v in pd.read_csv(sys.argv[1], sep=" ").groupby("tag")}
    out = {}
    for f in sorted(glob.glob(sys.argv[2] + "/sw*prh*.mat") + glob.glob(sys.argv[3] + "/sw*prh*.mat")):
        tag = re.search(r"(sw\d\d_\d+[a-z])", f)[1]
        if tag not in clicks or tag in ("sw14_106b", "sw14_114b", "sw14_119b"):  # left and right may be swapped there, T-1613
            continue
        m = scipy.io.loadmat(f, variable_names=["Aw", "p", "fs"])
        fs, t = float(m["fs"].squeeze()), clicks[tag]
        a = sg.sosfiltfilt(sg.butter(2, .1, fs=fs, output="sos"), np.nan_to_num(m["Aw"].astype(float)), axis=0)
        a /= np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-9)
        i = (np.arange(int(len(a) / fs)) * fs).astype(int)
        a, p = a[i], np.nan_to_num(m["p"].ravel())[i]
        gap = np.diff(t)
        odd = t[:-1][(gap < .25) | (gap > 4)]
        d, rows = np.diff(np.r_[0, (p > 200).astype(int), 0]), []
        for n, (x, y) in enumerate(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1))):
            deep = np.flatnonzero(p[x:y] > .7 * p[x:y].max()) + x
            if len(deep) < 300:
                continue
            for s in range(deep[0], deep[-1] - WIN, WIN):
                k = slice(np.searchsorted(t, s), np.searchsorted(t, s + WIN))
                if np.searchsorted(odd, s - 20) != np.searchsorted(odd, s + WIN + 20) or k.stop - k.start < 5:
                    continue
                v = a[s:s + WIN].mean(0)
                rows.append((n, (s - deep[0]) / (deep[-1] - deep[0]), p[s:s + WIN].mean(), v[0], v[2], v[1], np.log(np.median(np.diff(t[k])))))
        if len(rows) >= 60:
            out[tag] = np.array(rows)
    return out


def fit(w, y=None):
    """slopes of the log gap on back up and right side up, within dives, depth, place (straight and squared) and tilt taken out"""
    c = lambda v: v - np.bincount(w[:, 0].astype(int), v)[w[:, 0].astype(int)] / np.bincount(w[:, 0].astype(int))[w[:, 0].astype(int)]
    X = np.column_stack([c(v) for v in (w[:, 4], w[:, 5], w[:, 2], w[:, 1], w[:, 1] ** 2, w[:, 3], w[:, 3] ** 2)])
    return np.linalg.lstsq(X, c(w[:, 6] if y is None else y), rcond=None)[0][:2]


def moved(w):
    y = w[:, 6].copy()
    for d in np.unique(w[:, 0]):
        k = np.flatnonzero(w[:, 0] == d)
        if len(k) > 5:
            y[k] = np.roll(y[k], rng.integers(3, len(k) - 2))
    return y


if __name__ == "__main__":
    D = load()
    a = np.concatenate(list(D.values()))
    print(f"{len(D)} tags, {len(a)} windows of {WIN} s; belly up (back below the horizon) {100 * np.mean(a[:, 4] < 0):.0f}%, gap {np.exp(np.median(a[:, 6])):.2f} s")
    if "--planted" in sys.argv:
        null = np.array([np.mean([fit(w, moved(w)) for w in D.values()], 0) for _ in range(300)])
        lim = np.quantile(np.abs(null), .975, axis=0)
        for b in (0, .01, .02, .03, .05):
            hit = np.array([np.abs(np.mean([fit(w, moved(w) + b * w[:, 4] + b * w[:, 5]) for w in D.values()], 0)) > lim for _ in range(200)])
            print(f"gap {200 * b:.0f}% longer from belly up to back up, and from side to side: found in {100 * hit[:, 0].mean():.0f}% and {100 * hit[:, 1].mean():.0f}% of 200 sets")
    if "--real" in sys.argv:
        b = np.array([fit(w) for w in D.values()])
        null = np.array([np.mean([fit(w, moved(w)) for w in D.values()], 0) for _ in range(1000)])
        dates = {}
        for i, t in enumerate(D):
            dates.setdefault(t[:-1], []).append(i)
        g = list(dates.values())
        boot = np.array([b[np.concatenate([g[i] for i in rng.integers(len(g), size=len(g))])].mean(0) for _ in range(4000)])
        for j, word in enumerate(("1. back up against belly up", "2. right side up against left side up")):
            m = b[:, j].mean()
            print(f"{word}: gap {200 * m:+.1f}% (95% {200 * np.quantile(boot[:, j], .025):+.1f} to {200 * np.quantile(boot[:, j], .975):+.1f}), plus on {(b[:, j] > 0).sum()} of {len(b)} tags, two-sided p {(1 + (np.abs(null[:, j] - null[:, j].mean()) >= abs(m - null[:, j].mean())).sum()) / 1001:.4f}")
            print("      " + ", ".join(f"{t[2:]} {200 * v:+.0f}" for t, v in zip(D, b[:, j])))
