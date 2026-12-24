"""Second program, no shared code: no logarithm, no autocorrelation, no random phases. Usage: check.py DIR TAG [TAG ...]

The change of the acceleration from sample to sample, smoothed at 5 Hz, squared and summed over the axes, gives the power. Its
spectrum is read at a rate and its double, against the median of the spectrum. Chance: the power cut into pieces of 1 to 2 s, dealt anew.
"""
import sys

import numpy as np

rng = np.random.default_rng(9)
F = np.arange(10, 74, .5) / 60


def runs(x):
    e = np.flatnonzero(np.diff(np.concatenate([[0], x, [0]])))
    return e[::2], e[1::2]


def box(x, n):
    c = np.cumsum(np.concatenate([np.zeros((n, *x.shape[1:])), x]), 0)
    return np.roll((c[n:] - c[:-n]) / n, -(n // 2), 0)  # centered


def strength(w, f):
    w = np.minimum(w, np.quantile(w, .97))
    w = (w - w.mean()) * np.hanning(len(w))
    t = np.arange(len(w)) / f
    s = lambda q: np.abs(np.exp(-2j * np.pi * np.outer(q, t)) @ w)
    return (s(F) + s(2 * F)) / np.median(s(np.arange(.15, 2.5, .02)))


allz, table = [], {}
for tag in sys.argv[2:]:
    m = np.load(f"{sys.argv[1]}/oo{tag}.npz")
    fs, a, p, q = int(m["fs"]), np.nan_to_num(m["Aw"].astype(float)), np.nan_to_num(np.ravel(m["p"])), np.abs(np.degrees(np.ravel(m["pitch"])))
    a /= np.median(np.sqrt((a ** 2).sum(1)))
    mid = box(box(a, 2 * fs // 5), 2 * fs // 5)
    slow = box(box(mid, 4 * fs), 4 * fs)
    sway = np.sqrt(box(((mid - slow) ** 2).sum(1), 20 * fs))
    s, e = runs((sway < .025) & (p > 1.5))
    last = np.flatnonzero(p > 5)[-1]
    d = np.diff(box(a, fs // 10), axis=0, prepend=a[:1]) * fs
    d = d - box(d, fs)
    for x, y in zip(s, e):
        if y - x < 30 * fs or np.median(q[x:y]) > 70 or last < y + 60 * fs:
            continue
        w = box((d[x:y] ** 2).sum(1), fs // 5)[::fs // 10]
        v = strength(w, 10)
        null = []
        for _ in range(300):
            cut = np.cumsum(rng.integers(10, 21, len(w) // 10 + 2))
            pieces = np.split(w, cut[cut < len(w)])
            null.append(strength(np.concatenate([pieces[i] for i in rng.permutation(len(pieces))]), 10).max())
        null = np.array(null)
        z = (v.max() - null.mean()) / null.std()
        allz.append(z)
        table.setdefault(tag, []).append((x / fs, (y - x) / fs, 60 * F[v.argmax()], (1 + (null >= v.max()).sum()) / 301))
for t, v in table.items():
    print(t + ": " + "; ".join(f"{s:.0f} s, {n:.0f} long, {r:.1f} a minute (p {p:.3f})" for s, n, r, p in v))
print(f"{len(allz)} stretches: mean height over chance {np.mean(allz):+.2f} spreads, {np.mean(allz) * len(allz) ** .5:+.2f} standard errors")
