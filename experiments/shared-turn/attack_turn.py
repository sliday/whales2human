"""Checks made after the score. attack_turn.py gps.csv"""
import sys

import numpy as np

from shared_turn import grid, line, news, pairs, test
from tracks import ENC, load

T = load(sys.argv[1])
P = grid(T)
N, w = news(P)
rng = np.random.default_rng(8)
D, A, B, g, e, who = pairs(P, N)
k = D < 5
size = np.array([np.hypot(*r) for v in N.values() for r in v.values()])
print("size of the news, km/h: median %.2f, 90%% %.2f" % tuple(np.percentile(size, [50, 90])))
print("hours after the first fix of the encounter")
t0 = {i: min(v[0, 0] for v in T.values() if s_ <= v[0, 0] < e_) / 3600 for i, (s_, e_) in enumerate([(__import__("tracks").sec(x), __import__("tracks").sec(y)) for _, x, y in ENC])}
hours = {}
rows = []
for a in P:
    for q in N[a]:
        hours[(a, q)] = q
q_ = np.concatenate([[q for q in N[a] if q in N[b] and q in P[b] and any(__import__("tracks").sec(x) / 3600 <= q < __import__("tracks").sec(y) / 3600 for _, x, y in ENC)] for i, a in enumerate(P) for b in list(P)[i + 1:]])
assert len(q_) == len(D)
since = q_ - np.array([t0[i] for i in e])
for lo, hi in ((0, 12), (12, 24), (24, 48), (48, 1000)):
    line(f"{lo} to {hi} h", k & (since >= lo) & (since < hi), D, A, B, g, e, rng)
print("turning and speeding apart: the part of the news across and along the whale's own last hour")
own = lambda n, q: P[n][q] - P[n][q - 1]
U, V = (np.array([own(x.split("-")[i], int(q)) for x, q in zip(who, q_)]) for i in (0, 1))
U, V = U / np.maximum(np.linalg.norm(U, axis=1), 1e-9)[:, None], V / np.maximum(np.linalg.norm(V, axis=1), 1e-9)[:, None]
along = lambda X, Z: (X * Z).sum(1)
across = lambda X, Z: X[:, 0] * -Z[:, 1] + X[:, 1] * Z[:, 0]
for name, f in (("across (turning left or right)", across), ("along (faster or slower)", along)):
    a, b = f(A, U)[k], f(B, V)[k]
    c = (a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum())
    _, j = np.unique(g[k], return_inverse=True)
    s = np.bincount(j, a * b)
    z = rng.choice([-1., 1.], (9999, len(s))) @ s / np.sqrt((a * a).sum() * (b * b).sum())
    print(f"  {name:36s} {c:+.2f}, signs of blocks at random: p {(1 + (z >= c).sum()) / 10000:.4f}")
print("one pair-hour per hour and encounter (nearest pair), so that three whales do not count thrice")
near = {}
for i in np.flatnonzero(k):
    x = (e[i], q_[i])
    if x not in near or D[i] < D[near[x]]:
        near[x] = i
m = np.zeros(len(D), bool); m[list(near.values())] = True
line("nearest pair only", m, D, A, B, g, e, rng)
print("each pair with 8 hours or more")
for x in np.unique(who[k]):
    if (who[k] == x).sum() >= 8:
        i = k & (who == x)
        print(f"  {x}  {(A[i] * B[i]).sum() / np.sqrt((A[i] ** 2).sum() * (B[i] ** 2).sum()):+.2f}  {i.sum()} h, median {np.median(D[i]):.1f} km")
print("the same pairs by distance")
line("4405883-4405910, 2 to 5 km", (who == "4405883-4405910") & (D < 5), D, A, B, g, e, rng)
line("4405883-4405910, 5 to 10 km", (who == "4405883-4405910") & (D >= 5) & (D < 10), D, A, B, g, e, rng)
line("4405883-4405910, 10 km and more", (who == "4405883-4405910") & (D >= 10), D, A, B, g, e, rng)
big = np.minimum(np.linalg.norm(A, axis=1), np.linalg.norm(B, axis=1))
line("largest tenth of the news left out", k & (np.maximum(np.linalg.norm(A, axis=1), np.linalg.norm(B, axis=1)) < np.percentile(np.r_[np.linalg.norm(A[k], axis=1), np.linalg.norm(B[k], axis=1)], 90)), D, A, B, g, e, rng)
a, b = (X[k] / np.linalg.norm(X[k], axis=1)[:, None] for X in (A, B))
print("directions only, sizes ignored: %+.2f, p %.4f" % test(a, b, g[k], rng)[:2])
