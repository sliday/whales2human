"""Attempts to break the result, all chosen after the score.  python3 -I after.py"""
import sys
from itertools import combinations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import up_together as u  # noqa: E402

rng = np.random.default_rng(7)
d, lo, hi = u.load(u.MARCH)
real = u.joint(d, lo, hi)


def cases(d):
    """a, b, their dives, gap of starts (b minus a), gap of ends, for every joint coming up"""
    out = []
    for a, b in combinations(sorted(d), 2):
        for i in np.flatnonzero((d[a][:, 1] >= lo) & (d[a][:, 1] < hi)):
            j = abs(d[b][:, 1] - d[a][i, 1]).argmin()
            g = d[b][j] - d[a][i]
            if abs(g[1]) <= u.NEAR:
                out.append((a, b, i, j, g[0], g[1]))
    return out


def fitting(d, rng, turns=30):
    """As the planned dealing, but no dive may outlast the whale's own next start less one minute. Dives of a run change places in pairs,
    each dive about 2 x `turns` times, and a change that would not fit is not made."""
    out = {}
    for w, v in d.items():
        t = list(v[:, 1] - v[:, 0])
        room = np.maximum(np.r_[np.diff(v[:, 0]) - 1, np.inf], t)
        n, shift = len(t), rng.integers(u.BLOCK)
        run = (np.arange(n) + shift) // u.BLOCK
        for i, r in zip(np.tile(np.arange(n), turns), rng.random(n * turns)):
            low, high = max(0, run[i] * u.BLOCK - shift), min(n, (run[i] + 1) * u.BLOCK - shift)
            j = low + int(r * (high - low))
            if t[i] <= room[j] and t[j] <= room[i]:
                t[i], t[j] = t[j], t[i]
        out[w] = np.c_[v[:, 0], v[:, 0] + np.array(t)]
    return out


def line(name, r, null):
    print(f"{name:52s} apart {r:3.0f} by chance {null.mean():5.1f} ({np.percentile(null, 2.5):.0f} to {np.percentile(null, 97.5):.0f}) p {u.tail(r, null):.4f}", flush=True)


line("dealt so that no dive outlasts the next start", real[1], np.array([u.joint(fitting(d, rng), lo, hi)[1] for _ in range(1999)]))
line("whole records slid by up to 40 min", real[1], np.array([u.joint(u.slid(d, rng), lo, hi)[1] for _ in range(4999)]))
turned = lambda: {w: np.c_[v[:, 0], v[:, 0] + np.roll(v[:, 1] - v[:, 0], rng.choice([-3, -2, -1, 1, 2, 3]))] for w, v in d.items()}
line("each whale's dive times moved along by 1 to 3 dives", real[1], np.array([u.joint(turned(), lo, hi)[1] for _ in range(1999)]))

print("\nby the gap between the starts, min: joint cases and chance")
edge = [0, 2, 5, 10, 15, 20, 30, 1e9]
null = np.mean([np.histogram([abs(c[4]) for c in cases(u.deal(d, rng))], edge)[0] for _ in range(999)], 0)
for a, b, x, y in zip(edge, edge[1:], np.histogram([abs(c[4]) for c in cases(d)], edge)[0], null):
    print(f"  {a:2.0f} to {b if b < 1e8 else 'more'}: {x:2d}  {y:4.1f}")

apart = [c for c in cases(d) if abs(c[4]) > u.APART]
t = sorted(d[c[0]][c[2], 1] for c in apart)
print(f"\n{len(apart)} cases begun apart are {1 + sum(y - x > 5 for x, y in zip(t, t[1:]))} occasions more than 5 min from the next")
occasions = lambda w: (lambda s: (1 + sum(y - x > 5 for x, y in zip(s, s[1:]))) if s else 0)(sorted(w[c[0]][c[2], 1] for c in cases(w) if abs(c[4]) > u.APART))
line("the same, one vote for each occasion", occasions(d), np.array([occasions(u.deal(d, rng)) for _ in range(1999)]))
for w in u.MARCH:
    p = [x for x in combinations(u.MARCH, 2) if w not in x]
    line(f"without {w}", u.joint(d, lo, hi, pairs=p)[1], np.array([u.joint(u.deal(d, rng), lo, hi, pairs=p)[1] for _ in range(1999)]))
for name, a, b in (("hours 3 to 9", 0, 6), ("hours 9 to 27", 6, 24), ("hours 27 to 53", 24, 60)):
    x, y = lo + 60 * a, min(lo + 60 * b, hi)
    line(name, u.joint(d, x, y)[1], np.array([u.joint(u.deal(d, rng), x, y)[1] for _ in range(1999)]))

print("\nwho changes its dive? Minutes longer (+) or shorter (-) than the median of the six dives around it, in cases begun apart")


def usual(v, i):
    n = v[:, 1] - v[:, 0]
    k = [x for x in range(max(0, i - 3), min(len(n), i + 4)) if x != i]
    return n[i] - np.median(n[k])


def change(w):
    first, later = [], []
    for a, b, i, j, s, _ in cases(w):
        if abs(s) > u.APART:
            x, y = usual(w[a], i), usual(w[b], j)
            first.append(x if s > 0 else y); later.append(y if s > 0 else x)
    return np.mean(first), np.mean(later)


null = np.array([change(u.deal(d, rng)) for _ in range(1999)])
for k, name in enumerate(("the whale that went down first", "the whale that went down later")):
    print(f"  {name}: {change(d)[k]:+.1f}, in cases by chance {null[:, k].mean():+.1f} ({np.percentile(null[:, k], 2.5):+.1f} to {np.percentile(null[:, k], 97.5):+.1f})")

print("\nmedian gap of ends in the set of T-1434 with five other random seeds:",
      ", ".join(f"{u.tail(u.ends(d, lo, hi)[0], np.array([u.ends(u.deal(d, np.random.default_rng([s, k])), lo, hi)[0] for k in range(1999)]), True):.3f}" for s in range(5)))
