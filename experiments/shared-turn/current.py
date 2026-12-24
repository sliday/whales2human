"""Could a common current make the agreement? Made after the score. current.py gps.csv

A current carries both whales. It adds the same change of velocity to both. How large would that change have to be, and do the tracks show a tide?"""
import sys

import numpy as np

import shared_turn as s

T = s.load(sys.argv[1])
P = s.grid(T)
N, w = s.news(P)
D, A, B, g, e, who = s.pairs(P, N)
k = D < 5
rng = np.random.default_rng(20261223)
MS = 1 / 3.6
A, B, g, who, d = A[k], B[k], g[k], who[k], D[k]
r = s.agree(A, B)
size = np.sqrt(((A * A).sum() + (B * B).sum()) / (4 * len(A)))
both = np.sqrt(max((A * B).sum(), 0) / (2 * len(A)))
print(f"within 5 km: agreement {r:+.2f}; the news is {size:.2f} km/h on each axis ({size * MS:.2f} m/s), its common part {both:.2f} km/h ({both * MS:.2f} m/s)")
print("agreement that a common current alone would make, if its unforeseen change from hour to hour were, on each axis:")
print("  " + ", ".join(f"{c:.2f} m/s: {min(1, (c / MS) ** 2 / size ** 2):+.2f}" for c in (.05, .1, .15, .2, .3)))
V = {x: {q: p[q + 1] - p[q] for q in p if q + 1 in p} for x, p in P.items()}
v = np.array([np.hypot(*z) for p in V.values() for z in p.values()])
print(f"speed over an hour, all whales: tenth {np.percentile(v, 10) * MS:.2f}, quarter {np.percentile(v, 25) * MS:.2f}, middle {np.median(v) * MS:.2f} m/s; under 0.2 m/s in {(v * MS < .2).mean():.0%} of {len(v)} hours")
print("size of the change, both whales together (mean of the two): agreement as the angle between the two, which a small current cannot turn")
both_size = np.minimum(np.hypot(*A.T), np.hypot(*B.T)) * MS
cos = (A * B).sum(1) / (np.hypot(*A.T) * np.hypot(*B.T))
for lo, hi in ((0, .2), (.2, .4), (.4, .8), (.8, 9)):
    m = (both_size >= lo) & (both_size < hi)
    if m.sum() > 7:
        n = len(np.unique(g[m]))
        print(f"  the smaller of the two changes {lo:.1f} to {hi:.1f} m/s: mean cosine {cos[m].mean():+.2f}, within 45 degrees {(cos[m] > .707).mean():.0%} (by luck 25%), {m.sum()} pair-hours, {n} blocks, p {s.test(A[m], B[m], g[m], rng)[1]:.4f}")
# the tide: harmonics common to every whale of one set, fitted to the velocities of the hours
PER = {"M2": 12.4206, "S2": 12.0, "K1": 23.9345, "O1": 25.8193}
edge = [(s.sec(x) / 3600, s.sec(y) / 3600) for _, x, y in s.ENC]
row = [(x, q, z) for x, n in N.items() for q, z in n.items()]
q = np.array([a[1] for a in row]); Y = np.array([a[2] for a in row]); enc = np.array([next((i for i, (a, b) in enumerate(edge) if a <= h < b), -1) for h in q])
F = lambda h: np.concatenate([[np.cos(2 * np.pi * (h + .5) / p), np.sin(2 * np.pi * (h + .5) / p)] for p in PER.values()]).T
clean, real, null = Y.copy(), [], []
for i in np.unique(enc):
    m = enc == i
    if m.sum() < 60:
        continue
    X = F(q[m])
    fit = lambda y: X @ np.linalg.lstsq(X, y, rcond=None)[0]
    f = fit(Y[m]); clean[m] = Y[m] - f
    blocks = q[m] // 6; u, inv = np.unique(blocks, return_inverse=True); z = []
    for _ in range(999):
        t = rng.uniform(0, 2 * np.pi, len(u))[inv]; c, n = np.cos(t), np.sin(t)
        y = np.c_[c * Y[m][:, 0] - n * Y[m][:, 1], n * Y[m][:, 0] + c * Y[m][:, 1]]
        z.append((fit(y) ** 2).mean())
    z = np.array(z); got = (f ** 2).mean()
    print(f"  tide fitted to the news of {s.ENC[i][0] if i >= 0 else 'no set'}: {np.sqrt(got) * MS:.2f} m/s on each axis, by chance {np.sqrt(z.mean()) * MS:.2f} (to {np.sqrt(np.percentile(z, 95)) * MS:.2f}), p {(1 + (z >= got).sum()) / 1000:.3f}, {m.sum()} whale-hours")
M = {x: {} for x in N}
for (x, h, _), z in zip(row, clean):
    M[x][h] = z
D2, A2, B2, g2, *_ = s.pairs(P, M); k2 = D2 < 5
print("  agreement within 5 km after taking the fitted tide away: %+.2f, p %.4f" % s.test(A2[k2], B2[k2], g2[k2], rng)[:2])
