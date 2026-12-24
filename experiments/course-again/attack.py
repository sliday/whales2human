"""Attempts to break it, chosen after the score. attack.py S06"""
import sys

import numpy as np

import course_again as c
import heading_turn as h

rng = np.random.default_rng(8)
R = c.load(sys.argv[1], c.TEN)
N = c.news(R, 600)
M = h.mates(N)
for d in ("sw14_106", "sw14_114", "sw15_100"):
    c.show(N, 600, rng, f"without {d}", [m for m in M if not m[0].startswith(d)], 4999)
for name, ok in (("both deeper than 100 m on average in the next ten minutes", lambda x, y: min(x, y) > 100), ("one of them shallower", lambda x, y: min(x, y) <= 100)):
    T = []
    for a, b, _ in M:                                                   # chance: only the times of the second whale are moved, as in heading_turn
        depth = lambda t, s: R[t][2][s - R[t][0]:s - R[t][0] + 600].mean()
        keep = [s for s in N[a] if s in N[b] and ok(depth(a, s), depth(b, s))]
        q = {**N, a: {s: N[a][s] for s in keep}}
        T += h.tables(q, [(a, b, 0)], 600)
    r, p, m, hi = h.test(T, rng, 4999)
    print(f"{name}: {r:+.3f}, by chance {m:+.3f} (to {hi:+.3f}), p {p:.4f}, {sum(x[4] for x in T)} moments")
for by in (-120, -30, 30, 120):
    S = c.load(sys.argv[1], {t: v + (by if t[-1] == "b" else 0) for t, v in c.TEN.items()})
    c.show(c.news(S, 600), 600, rng, f"second clocks {by:+d} s", n=1999)
spaced = {t: {s: v for s, v in x.items() if s % 600 == 0} for t, x in N.items()}
a = [(x, y) for x, y, _ in M]
A, B = (np.concatenate([[spaced[p[i]][s] for s in sorted(spaced[p[0]]) if s in spaced[p[1]]] for p in a]) for i in (0, 1))
r = lambda u, v: (u * v).sum() / np.sqrt((u * u).sum() * (v * v).sum())
print(f"windows that do not overlap: {r(A, B):+.3f}, {len(A)} moments")
turn = lambda t, s: np.degrees(np.angle(np.exp(1j * (np.arctan2(*(R[t][1][s - R[t][0] + 600] - R[t][1][s - R[t][0]])[::-1]) - np.arctan2(*(R[t][1][s - R[t][0]] - R[t][1][s - R[t][0] - 600])[::-1])))))
for x, y in a:
    s = [s for s in sorted(N[x]) if s in N[y] and s % 600 == 0]
    u, v = np.array([[turn(x, q), turn(y, q)] for q in s]).T
    big = (abs(u) > 45) & (abs(v) > 45)
    print(f"  {x[5:]} {y[5:]}: both turned by over 45 degrees in {big.sum()} of {len(s)} ten minutes, to the same side in {(np.sign(u) == np.sign(v))[big].sum()}")
