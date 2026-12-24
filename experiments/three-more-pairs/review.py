"""Checks after the review of #2501 by @siriusfreak, all after the score. review.py clall.txt S06"""
import sys
from itertools import permutations

import numpy as np
from scipy.io import loadmat

import three_more_pairs as t

path, folder = sys.argv[1:3]
H, _ = t.hunts(path, folder)
rng = np.random.default_rng(5)


def band(g):
    """(listener, its hunt, companion, its hunt) begun 3 to 15 min apart"""
    for a, b in permutations(sorted(g.start), 2):
        if a[:8] == b[:8]:
            for i, x in enumerate(g.start[a]):
                for j, y in enumerate(g.start[b]):
                    if t.NEAR <= abs(x - y) < t.FAR:
                        yield a, i, b, j


def score(g, L, slots, back=0.0):
    out = {}
    for a, i, b, j in slots:
        end = g.start[b][j] + L[b][j]
        age, x = end - back - g.start[a][i], L[a][i]
        if age >= t.YOUNG and x > age:
            o = np.delete(L[a], i)
            o = o[o > age]
            if len(o):
                out[a, i, b, j] = x - o.mean()
    return out


def p(g, slots, n=9999, back=0.0):
    real = np.mean(list(score(g, g.length, slots, back).values()))
    null = np.array([np.mean(q) if (q := list(score(g, g.dealt(rng), slots, back).values())) else np.nan for _ in range(n)])
    null = null[~np.isnan(null)]
    return real, null.mean(), (1 + (null <= real + 1e-9).sum()) / (1 + len(null))


g = t.Pairs(H)
S = list(band(g))
real = score(g, g.length, S)
print("1 without one case at a time (its two hunts are not compared in chance either)")
for k in real:
    r = p(g, [s for s in S if s != k])
    print(f"  without {k[0][2:]} hunt {k[1] + 1}: {r[0]:+.2f} min, p {r[2]:.3f}")
first = {u: v[(v[:, 0] - t.ON[u] / 60) * 60 >= t.SILENT] for u, v in H.items()}
print("  first hunts begun under 480 s after tag-on, left out by T-1229:", ", ".join(u[2:] for u in sorted(H) if len(first[u]) < len(H[u])))
q = t.Pairs(first)
r = p(q, list(band(q)))
print(f"  without them: {len(score(q, q.length, list(band(q))))} cases, {r[0]:+.2f} min, p {r[2]:.3f}")
print("  lengths of 100a's hunts in order:", g.length["sw15_100a"].round(1).tolist())

print("2 where the listener's end falls, minutes after the companion's, every pair of hunts begun 3 to 15 min apart")
for a, i, b, j in S:
    d = g.start[a][i] + g.length[a][i] - g.start[b][j] - g.length[b][j]
    print(f"  {a[2:]} hunt {i + 1} against {b[2:]} hunt {j + 1}: {d:+.1f}{', planned case' if (a, i, b, j) in real else ''}{', in the row from 10 min before' if (a, i, b, j) in score(g, g.length, S, 10.0) else ''}")

print("3 depth: the companion after its last click, and at the time the listener reaches 5 m")
P = {}
for u in H:
    m = loadmat(f"{folder}/{u}prh10.mat", variable_names=["p", "fs"])
    P[u] = np.ravel(m["p"]).astype(float), float(np.ravel(m["fs"])[0])


def depth(u, minute):
    z, fs = P[u]
    k = int((minute * 60 - t.ON[u]) * fs)
    return z[k] if 0 <= k < len(z) else np.nan


def up(u, minute):
    while depth(u, minute) > 5:
        minute += 1 / 60
    return minute


for a, i, b, j in real:
    e, f = g.start[b][j] + g.length[b][j], g.start[a][i] + g.length[a][i]
    s, r = up(b, e), up(a, f)
    print(f"  {a[2:]} hunt {i + 1}: companion {depth(b, e):.0f} m deep at its last click, up {s - e:.1f} min later; listener up {r - s:+.1f} min after it, companion then at {depth(b, r):.0f} m")

print("4 the planted model: chance that none of five listeners stops within three minutes when half do:", round(.5 ** 5, 3))
