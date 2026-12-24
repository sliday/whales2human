"""After the review of #2373 by @siriusfreak: how often would any smaller set lose these scores? subsets.py clall.txt

Random sets of dates (T-1387) or tags (T-1376), as many as are left without the exposed whales, scored by the merged programs.
Then the exposed and the others apart, with the marks dealt out again among dates or tags."""
import sys

import numpy as np

import recheck as r  # noqa: F401, sets the paths
import dive_memory as d
import good_hunt as g

rng, X = np.random.default_rng(3), r.EXPOSED


def two(tags, n=999):
    """the correlation, and its two-sided p"""
    real, null = {}, {}
    for t, (rate, depth) in tags.items():
        near = g.nearness(depth)
        ok = np.isfinite(rate) & np.isfinite(near)
        if ok.sum() >= 4:
            x, y = g.ranks(rate[ok]), g.ranks(near[ok])
            real.setdefault(t[:8], []).append((x * y).mean())
            null.setdefault(t[:8], []).append((rng.permuted(np.tile(x, (n, 1)), axis=1) * y).mean(1))
    a, b = np.mean([np.mean(v) for v in real.values()]), np.mean([np.mean(v, 0) for v in null.values()], 0)
    return a, (1 + (abs(b) >= abs(a) - 1e-12).sum()) / (n + 1), {k: np.mean(v) for k, v in real.items()}


def dealt(value, mark, n=9999):
    """difference of the means, marked minus others, and its p with the marks dealt out again"""
    v, m = np.array(list(value.values())), np.array([mark[k] for k in value])
    f = lambda q: v[q].mean() - v[~q].mean()
    real = f(m)
    return real, (1 + sum(abs(f(rng.permutation(m))) >= abs(real) - 1e-12 for _ in range(n))) / (n + 1)


tags = g.load(sys.argv[1])
dates = sorted({t[:8] for t in tags})
left = {t[:8] for t in tags if t not in X}
print(f"T-1387, opposite sign: {len(left)} of {len(dates)} dates are left without the exposed")
p = []
for _ in range(1000):
    some = set(rng.choice(dates, len(left), replace=False))              # one set per draw. Until the second review a new one was drawn for every tag
    p.append(two({t: v for t, v in tags.items() if t[:8] in some})[1])
p = np.array(p)
print(f"  {len(left)} dates at random, 1,000 times: two-sided p above .05 in {(p > .05).mean():.0%}, median p {np.median(p):.3f}; as large as .27 in {(p >= .27).mean():.0%}")
a, q, by = two({t: v for t, v in tags.items() if t in X}, 4999)
print(f"  the {len(by)} dates of exposed tags alone {a:+.3f}, two-sided p {q:.4f}")
_, _, by = two(tags)
print("  exposed minus others, by date {:+.3f}, marks dealt out again p {:.3f}".format(*dealt(by, {k: any(t in X for t in tags if t[:8] == k) for k in by})))
data = d.load(sys.argv[1])
names, n = sorted(data), sum(t not in X for t in data)
print(f"T-1376: {n} of {len(names)} tags are left")
for k in d.TARGETS:
    p = np.array([d.score([data[t][k] for t in rng.choice(names, n, replace=False)], rng, 999)[2] for _ in range(500)])
    value = {t: d.alike(d.ranks(data[t][k])) + 1 / (len(data[t][k]) - 1) for t in names}
    diff = dealt(value, {t: t in X for t in names})
    print(f"  {k:7s} {n} tags at random, 500 times: p above .05 in {(p > .05).mean():.0%}, as large as without the exposed in "
          f"{(p >= d.score([data[t][k] for t in names if t not in X], rng, 999)[2]).mean():.0%}; exposed minus others {diff[0]:+.3f}, p {diff[1]:.3f}")
