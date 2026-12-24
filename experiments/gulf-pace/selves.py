"""Is a whale more like itself some minutes later than like the whales around it? Written after the score, without a vote.

    python3 selves.py DATA SITE [SITE ...]

Every moment T of a whale i with a companion j, both heard before T, i also later: pace of i in the 4 minutes before T, pace of j in the same 4
minutes, pace of i in 4 minutes that begin later. The same whales, moments and weights for both comparisons."""
import sys
import warnings
from collections import defaultdict
from multiprocessing import Pool

import numpy as np

from breaks import angles, closest
from pace import BACK, Gulf

LAGS = 300, 600, 900, 1200


def moments(G, lag, back=BACK, step=120.0):
    """back: length of the three windows in seconds"""
    mates, o = defaultdict(list), []
    for i, j in zip(G.I, G.J):
        mates[i].append(j), mates[j].append(i)
    for i in mates:
        z = lambda v: (v - G.mean[i]) / G.sd
        for T in np.arange(G.first[i] + back, G.last[i] - lag - back + 1, step):
            own, later = G.level(i, T - back, T, back // 60 + 1), G.level(i, T + lag, T + lag + back, back // 60 + 1)
            if np.isfinite([own, later]).all():
                v = [z(x) for x in (G.level(j, T - back, T, back // 60 + 1) for j in mates[i]) if np.isfinite(x)]
                o += [(i, z(own), x, z(later), 1 / len(v)) for x in v]        # one row for each companion
    return np.array(o)


def like(G, o, reps=2000):
    """likeness of the later pace with the own earlier one, with that of a companion, and the difference. Every whale of equal weight, days drawn anew"""
    i = o[:, 0].astype(int)
    w = o[:, 4] / np.bincount(i, o[:, 4])[i]
    k = np.unique(G.day[i], return_inverse=True)[1]
    n = k.max() + 1
    s = lambda v: np.bincount(k, w * v, n)
    x, y, l = o[:, 1], o[:, 2], o[:, 3]
    P = np.column_stack([s(x * l), s((x * x + l * l) / 2), s(y * l), s((y * y + l * l) / 2)])
    f = lambda D: (lambda q: np.column_stack([q[:, 0] / q[:, 1], q[:, 2] / q[:, 3], q[:, 0] / q[:, 1] - q[:, 2] / q[:, 3]]))(D @ P)
    rng = np.random.default_rng(0)
    c = f(np.array([np.bincount(rng.integers(n, size=n), minlength=n) for _ in range(reps)], float))
    return f(np.ones((1, n)))[0], np.percentile(c, [2.5, 97.5], 0), len(set(i)), n


def show(name, r):
    a, (lo, hi), whales, days = r
    print(f"  {name}: " + ", ".join(f"{n} {x:+.2f} ({p:+.2f} to {q:+.2f})" for n, x, p, q in zip(("itself", "companion", "difference"), a, lo, hi)) + f", {whales} whales, {days} days")


def model(a):
    """paces drawn anew for these whales. Shares of the spread: the hour, the whale itself, changes of its own over ten minutes. Noise of a minute on top. No whale minds another"""
    G, (hour, whale, slow, noise), seed = a
    rng = np.random.default_rng(seed)
    G.p = [p.copy() for p in G.p]
    level, last = {}, {}
    for q in np.argsort(G.first):
        c, t = G.site[q], G.t[q]
        r = np.exp(-(G.first[q] - last.get(c, -1e12)) / 3 / 3600)
        level[c], last[c] = r * level.get(c, 0.0) + np.sqrt(1 - r * r) * rng.normal(), G.first[q]
        own, x = rng.normal(), np.zeros(len(t))
        for n in range(len(t)):
            r = np.exp(-(t[n] - t[n - 1]) / 600) if n else 0.0
            x[n] = r * x[n - 1] + np.sqrt(1 - r * r) * rng.normal()
        G.p[q] = G.mean[q] + 0.1 * (np.sqrt(hour) * level[c] + np.sqrt(whale) * own + np.sqrt(slow) * x + np.sqrt(noise) * rng.normal(size=len(t)))
    G.settle()
    return [G.at_once(reps=2)[0], *(v for lag in (300, 600, 900) for v in like(G, moments(G, lag), 2)[0][:2]), G.beyond(G.ahead(), 2)[0]]


def main(data, sites):
    G = Gulf(data, sites)
    print("likeness of a whale's pace with its own pace some minutes before, and with that of a companion then")
    for lag in LAGS:
        show(f"{lag / 60:.0f} minutes", like(G, moments(G, lag)))
    print("10 minutes, tried to break")
    keep, s = (G.I, G.J), angles(G, data, sites)
    c = np.array([closest(s, i, j) for i, j in zip(*keep)])
    for x in (0.03, 0.05, 0.08):
        G.I, G.J = keep[0][c >= x], keep[1][c >= x]
        show(f"angles never nearer than {x}", like(G, moments(G, 600)))
    G.I, G.J = keep
    o = moments(G, 600)
    d = G.day[o[:, 0].astype(int)]
    top = np.argsort(-np.array([len(set(o[d == q, 0])) for q in range(len(G.names))]))
    show("without the day with most whales", like(G, o[d != top[0]]))
    show("without the three days with most whales", like(G, o[~np.isin(d, top[:3])]))
    old = G.p
    m = np.array([np.median(v) if len(v) else np.nan for v in old])
    lo, hi = np.nanpercentile(m[G.good], [2, 98])
    G.p = [np.clip(v, lo, hi) for v in old]
    G.settle()
    show(f"paces cut off at {np.exp(lo):.2f} and {np.exp(hi):.2f} s", like(G, moments(G, 600)))
    G.p = old
    G.settle()
    print("drawn paces, no whale minds another, 200 draws: likeness at once | itself and companion after 5, 10, 15 minutes | coefficient of the forecast")
    seen = [G.at_once(reps=2)[0], *(v for lag in (300, 600, 900) for v in like(G, moments(G, lag), 2)[0][:2]), G.beyond(G.ahead(), 2)[0]]
    print("  seen: " + " ".join(f"{v:+.2f}" for v in seen))
    with Pool() as pool:
        for name, v in (("a pace of the hour and one of the whale", (0.5, 0.4, 0.1, 0.3)), ("a pace of the hour, own changes over ten minutes, no pace of the whale", (0.6, 0.0, 0.4, 0.3))):
            r = np.percentile(pool.map(model, [(G, v, k) for k in range(200)]), [2.5, 50, 97.5], 0)
            print(f"  {name}: " + " ".join(f"{m:+.2f}" for m in r[1]) + f" ({r[0, -1]:+.2f} to {r[2, -1]:+.2f})")


if __name__ == "__main__":
    warnings.simplefilter("ignore")
    main(sys.argv[1], sys.argv[2:])
