"""Is it a common turn, or only a common course that drifts? turns.py S06   chosen after the score

The weights of the test add up to .80. A whale that holds its course therefore leaves news too: a fifth of its course. Two whales on one
course that drifts through the day would agree without any turn at the same time. Here only turns count: the signed angle between the
course of the next minutes and that of the last ones (or of the last half hour). It is zero for a steady course."""
import sys

import numpy as np

import course_again as c
import heading_turn as h
import silence_course as sc

rng = np.random.default_rng(3)
SETS = {"three new pairs": c.TEN, "six old pairs": sc.OLD}


def turns(R, w, past):
    """tag -> {time: signed turn in radians, at most a quarter turn counted}"""
    out = {}
    for k, (t0, C, _) in R.items():
        z = C[:, 0] + 1j * C[:, 1]
        out[k] = {t: float(np.clip(np.angle((z[t - t0 + w] - z[t - t0]) * np.conj(z[t - t0] - z[t - t0 - past])), -np.pi / 2, np.pi / 2))
                  for t in range(int(np.ceil((t0 + max(past, w)) / 300)) * 300, t0 + len(C) - 1 - w, 300)}
    return out


def agree(T, pairs, w, n=4999):
    """correlation of the turns through zero; chance: the second whale moved round its own record by half an hour or more"""
    num, a2, b2, parts = 0, 0, 0, []
    for x, y, _ in pairs:
        s = [t for t in sorted(T[x]) if t in T[y]]
        A, tb = np.array([T[x][t] for t in s]), sorted(T[y])
        whole, at, far = np.array([T[y][t] for t in tb]), np.searchsorted(tb, s), int(np.ceil(max(1800, 2 * w) / 300))
        k = np.r_[0, np.arange(far, len(whole) - far + 1)]
        B = whole[(at[None] + k[:, None]) % len(whole)]
        parts.append(((A * B).sum(1), (A * A).sum(), (B * B).sum(1), len(s)))
    f = lambda j: sum(p[0][i] for p, i in zip(parts, j)) / np.sqrt(sum(p[1] for p in parts) * sum(p[2][i] for p, i in zip(parts, j)))
    real, null = f([0] * len(parts)), np.array([f([rng.integers(1, len(p[0])) for p in parts]) for _ in range(n)])
    return real, null.mean(), np.quantile(null, .95), (1 + (null >= real).sum()) / (n + 1), sum(p[3] for p in parts), [p[0][0] / np.sqrt(p[1] * p[2][0]) for p in parts]


for name, add in SETS.items():
    R = c.load(sys.argv[1], add)
    print(name)
    for w, past in ((300, 300), (600, 600), (600, 1800), (1200, 1200), (1800, 1800)):
        T = turns(R, w, past)
        r, m, hi, p, n, each = agree(T, h.mates(R), w)
        print(f"  turn between the last {past // 60} and the next {w // 60} min: {r:+.3f}, by chance {m:+.3f} (to {hi:+.3f}), p {p:.4f}, {n} moments; by pair " + " ".join(f"{e:+.2f}" for e in each)
              + f"; median size {np.degrees(np.median([abs(v) for x in T.values() for v in x.values()])):.0f} degrees")
    N = c.news(R, 600)                                                  # the planned news, split into its part along the own last course and across it
    for part in ("along the own last course", "across it"):
        M = {k: {} for k in N}
        for k, (t0, C, _) in R.items():
            for t, v in N[k].items():
                u = h.unit(C[t - t0] - C[t - t0 - 600])
                q = u if part[0] == "a" and part[1] == "l" else np.array([-u[1], u[0]])
                M[k][t] = (v @ q) * q
        c.show(M, 600, rng, f"  the planned news, {part}", n=4999)
