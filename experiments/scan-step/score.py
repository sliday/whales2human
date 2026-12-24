"""Does a hunting sperm whale turn by a fixed step from click to click? See plan.md.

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
WIN = 20  # s


def nose(path):
    """depth and the direction of the nose in the frame of the earth, once a second, body strokes smoothed away (below 0.08 Hz)"""
    m = scipy.io.loadmat(path, variable_names=["Aw", "Mw", "p", "fs"])
    fs = float(m["fs"].squeeze())
    lo = sg.butter(2, .08, fs=fs, output="sos")
    a, b = (sg.sosfiltfilt(lo, np.nan_to_num(m[k].astype(float)), axis=0) for k in ("Aw", "Mw"))
    up = a / np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-9)
    north = b - (b * up).sum(1, keepdims=True) * up
    north /= np.maximum(np.linalg.norm(north, axis=1, keepdims=True), 1e-9)
    east = np.cross(north, up)
    f = np.stack([north[:, 0], east[:, 0], up[:, 0]], 1)
    i = (np.arange(int(len(f) / fs)) * fs).astype(int)
    return np.nan_to_num(m["p"].ravel())[i], f[i]


def windows(p, f, t):
    """(dive, place in the bottom part from 0 to 1, depth, log median gap of the clicks, log turning of the nose in degrees a second)"""
    turn = np.degrees(np.arccos(np.clip((f[1:] * f[:-1]).sum(1) / np.maximum(np.linalg.norm(f[1:], axis=1) * np.linalg.norm(f[:-1], axis=1), 1e-9), -1, 1)))
    d = np.diff(np.r_[0, (p > 200).astype(int), 0])
    gap, out = np.diff(t), []
    odd = t[:-1][(gap < .25) | (gap > 4)]  # buzzes and pauses
    for n, (x, y) in enumerate(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1))):
        deep = np.flatnonzero(p[x:y] > .7 * p[x:y].max()) + x
        if len(deep) < 300:
            continue
        for s in range(deep[0], deep[-1] - WIN, WIN):
            i = slice(np.searchsorted(t, s), np.searchsorted(t, s + WIN))
            j = np.searchsorted(odd, s - 20), np.searchsorted(odd, s + WIN + 20)
            if j[0] != j[1] or i.stop - i.start < 8:
                continue
            out.append((n, (s - deep[0]) / (deep[-1] - deep[0]), p[s:s + WIN].mean(), np.log(np.median(np.diff(t[i]))), np.log(turn[s:s + WIN].mean())))
    return np.array(out)


def load():
    clicks = {k: np.sort(v.sss.values) for k, v in pd.read_csv(sys.argv[1], sep=" ").groupby("tag")}
    out = {}
    for f in sorted(glob.glob(sys.argv[2] + "/sw*prh*.mat") + glob.glob(sys.argv[3] + "/sw*prh*.mat")):
        t = re.search(r"(sw\d\d_\d+[a-z])", f)[1]
        if t in clicks and t not in ("sw14_106b", "sw14_114b", "sw14_119b", "sw16_133b"):  # their compass or acceleration is at fault
            w = windows(*nose(f), clicks[t])
            if len(w) >= 40:
                out[t] = w
    return out


def rest(w, y):
    """what is left of y within dives, depth and the place in the dive taken out"""
    c = lambda v: v - np.array([v[w[:, 0] == d].mean() for d in w[:, 0]])
    X = np.column_stack([c(w[:, 2]), c(w[:, 1]), c(w[:, 1] ** 2)])
    v = c(y)
    return v - X @ np.linalg.lstsq(X, v, rcond=None)[0]


def slope(w, y=None):
    x, y = rest(w, w[:, 3]), rest(w, w[:, 4] if y is None else y)
    return x @ y / (x @ x)


def shifted(w):
    """the turning of each dive moved round by a random part of the dive: keeps both runs, breaks their tie"""
    y = w[:, 4].copy()
    for d in np.unique(w[:, 0]):
        k = np.flatnonzero(w[:, 0] == d)
        if len(k) > 3:
            y[k] = np.roll(y[k], rng.integers(2, len(k) - 1))
    return y


def test(data, n=500):
    b = np.array([slope(w) for w in data.values()])
    null = np.array([np.mean([slope(w, shifted(w)) for w in data.values()]) for _ in range(n)])
    dates = {}
    for i, t in enumerate(data):
        dates.setdefault(t[:-1], []).append(i)
    k = list(dates.values())
    boot = [b[np.concatenate([k[i] for i in rng.integers(len(k), size=len(k))])].mean() for _ in range(4000)]
    return b, *np.quantile(boot, [.025, .975]), (1 + (null <= b.mean()).sum()) / (n + 1), null


if __name__ == "__main__":
    data = load()
    n = {t: len(w) for t, w in data.items()}
    print(f"{len(data)} tags, {len({t[:-1] for t in data})} dates, {sum(n.values())} windows of {WIN} s; gap of the clicks {np.exp(np.median(np.concatenate([w[:, 3] for w in data.values()]))):.2f} s, spread within a tag {100 * np.mean([rest(w, w[:, 3]).std() for w in data.values()]):.0f}%; turning {np.exp(np.median(np.concatenate([w[:, 4] for w in data.values()]))):.1f} degrees a second, spread {100 * np.mean([rest(w, w[:, 4]).std() for w in data.values()]):.0f}%")
    if "--planted" in sys.argv:
        _, _, _, _, null = test(data, 300)
        limit = np.quantile(null, .025)
        for b in (0, -.1, -.2, -.3, -.5, -1):
            hit = [np.mean([slope(w, shifted(w) + b * rest(w, w[:, 3])) for w in data.values()]) for _ in range(200)]
            print(f"planted slope {b:+.1f}: found in {100 * np.mean(np.array(hit) < limit):.0f}% of 200 sets, measured {np.mean(hit):+.2f}")
    if "--real" in sys.argv:
        b, lo, hi, p, null = test(data)
        print(f"THE VOTE: slope of turning on the gap {b.mean():+.2f} (95% {lo:+.2f} to {hi:+.2f}), below zero on {(b < 0).sum()} of {len(b)} tags, one-sided p {p:.4f}; dives moved round {null.mean():+.2f}")
        print("   by tag " + ", ".join(f"{t[2:]} {v:+.2f}" for t, v in zip(data, b)))
