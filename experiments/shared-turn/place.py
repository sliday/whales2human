"""Is it the place? Two whales at the same spot on the same course, but on different days. place.py gps.csv [--plan]

If a slope or a feeding ground turns every whale that comes by, the news of such hours agrees as well as that of companions."""
import itertools
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from shared_turn import grid, news
from tracks import load


def visits(P, N, km=3.0, deg=60, apart=24, slowest=.5):
    """pairs of hours of whales at one place (within km), coming on one course (within deg), at least `apart` hours from each other"""
    rows = [(k, q, P[k][q], P[k][q] - P[k][q - 1], N[k][q]) for k in N for q in N[k]]
    X, V, R = (np.array([r[i] for r in rows]) for i in (2, 3, 4))
    q, w = np.array([r[1] for r in rows]), np.array([r[0] for r in rows])
    s = np.linalg.norm(V, axis=1)
    out = []
    for i in range(len(rows)):
        d = np.linalg.norm(X - X[i], axis=1)
        c = (V @ V[i]) / np.maximum(s * s[i], 1e-9)
        for j in np.flatnonzero((d < km) & (c > np.cos(np.radians(deg))) & (np.abs(q - q[i]) >= apart) & (s > slowest)):
            if j > i and s[i] > slowest:
                out.append((i, j))
    return np.array(out), R, q, w


def score(I, R):
    A, B = R[I[:, 0]], R[I[:, 1]]
    return (A * B).sum() / np.sqrt((A * A).sum() * (B * B).sum())


def turned(R, q, w, rng):
    """news of every whale turned by a random angle per six hours"""
    _, k = np.unique(np.char.add(np.char.add(w.astype(str), "/"), (q // 6).astype(str)), return_inverse=True)
    t = rng.uniform(0, 2 * np.pi, k.max() + 1)[k]
    return np.c_[np.cos(t) * R[:, 0] - np.sin(t) * R[:, 1], np.sin(t) * R[:, 0] + np.cos(t) * R[:, 1]]


def test(I, R, q, w, rng, n):
    r = score(I, R)
    null = np.array([score(I, turned(R, q, w, rng)) for _ in range(n)])
    return r, (1 + (null >= r).sum()) / (n + 1), np.percentile(null, [2.5, 95, 97.5])


def planted(a):
    """answer hidden: news turned at random, then a push that depends only on the place (cells of 6 km, blurred) is mixed in"""
    path, share, seed = a
    rng = np.random.default_rng(seed)
    P = grid(load(path))
    N, _ = news(P)
    I, R, q, w = visits(P, N)
    X = np.array([P[k][h] for k in N for h in N[k]])
    sd, hit, got = np.sqrt((R ** 2).mean()), [], []
    for _ in range(25):
        c = rng.uniform(X.min(0) - 10, X.max(0) + 10, (int(np.prod(np.ptp(X, axis=0) + 20) / 36), 2))
        v = rng.normal(0, 1, c.shape)
        W = np.exp(-((X[:, None] - c[None]) ** 2).sum(2) / (2 * 3.0 ** 2))
        push = W @ v / np.sqrt((W ** 2).sum(1))[:, None]
        Z = np.sqrt(1 - share) * turned(R, q, w, rng) + np.sqrt(share) * sd * push
        r, p, _ = test(I, Z, q, w, rng, 199)
        hit.append(p <= .05); got.append(r)
    return share, np.mean(hit), np.mean(got)


def main():
    path = sys.argv[1]
    P = grid(load(path))
    N, _ = news(P)
    I, R, q, w = visits(P, N)
    two = w[I[:, 0]] != w[I[:, 1]]
    print(f"{len(I)} pairs of visits at least a day apart, {two.sum()} by two different whales, {(~two).sum()} by one whale; {len(np.unique(I))} different hours, {len(set(zip(w[I.ravel()], q[I.ravel()] // 6)))} blocks, {len(np.unique(w[I.ravel()]))} whales")
    if "--plan" in sys.argv:
        with ProcessPoolExecutor(6) as ex:
            r = list(ex.map(planted, [(path, s, 10 * i + j) for i, s in enumerate((0, .2, .3, .5, .7)) for j in range(6)]))
        for s in (0, .2, .3, .5, .7):
            print(f"  the place makes {s:.0%} of the news: found in {np.mean([h for x, h, _ in r if x == s]):.0%} of 150 seas, agreement then {np.mean([g for x, _, g in r if x == s]):+.2f}")
        return
    rng = np.random.default_rng(20261225)

    def line(name, I, n=1999):
        if len(I) < 25:
            print(f"  {name:42s} too few ({len(I)})"); return
        r, p, c = test(I, R, q, w, rng, n)
        print(f"  {name:42s} {r:+.3f}, chance {c[0]:+.2f} to {c[2]:+.2f}, p {p:.4f}; {len(I)} pairs of visits")
    line("same place and course, another day", I, 9999)
    line("two different whales", I[two]); line("one whale coming back", I[~two])
    for name, kw in (("within 1.5 km", {"km": 1.5}), ("within 5 km", {"km": 5.0}), ("course within 30 degrees", {"deg": 30}), ("any course", {"deg": 180}), ("at least 6 hours apart", {"apart": 6}), ("at least 3 days apart", {"apart": 72})):
        line(name, visits(P, N, **kw)[0], 999)


if __name__ == "__main__":
    main()
