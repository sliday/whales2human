"""Is the common course inside the Gulf that of one recording, or of the whole day? Asked by @siriusfreak in review, no vote.    python3 inner_days.py inner-tracks.csv.gz

One whale of every pair is replaced by a whale of the same recorder and day from another recording, within 20 degrees of its bearing."""
import sys

import numpy as np

import aeon as A
import far as F

files = F.read(sys.argv[1])[0]
day, x = F.pairs(files)
c, a, b, p, q = x.T
rec = np.array([k[0] for k, v in files.items() for i, m in enumerate(v) for n in v[:i]
                if min(m[-1, 0], n[-1, 0]) - max(m[0, 0], n[0, 0]) >= F.OVERLAP and len(F.pairs({k: [m, n]})[0])])
assert len(rec) == len(day)
W = [(k[0], k[1], w[:, 1].mean(), F.drift(w)[0]) for k, v in files.items() for w in v if len(w) >= 4]
R, D, B, Z = map(np.array, zip(*W))


def null(reps=2000, seed=0):
    rng, pool = np.random.default_rng(seed), []
    for n in range(len(day)):
        for keep, gone in ((b[n], p[n]), (a[n], q[n])):
            near = (abs(F.turn(B - gone)) < 20) & (D == day[n]) & (R != rec[n])
            pool.append((n, c[n] * keep, Z[near]))
    by = {}
    for n, k, z in pool:
        if len(z):
            by.setdefault(n, []).append((k, z))
    out = np.zeros(reps)
    for r in range(reps):
        y = np.array([k * rng.choice(z) for k, z in (o[rng.integers(len(o))] for o in by.values())])
        out[r] = y.sum() / abs(y).sum()
    return out, sorted(by)


if __name__ == "__main__":
    s = (c * a * b).sum() / abs(c * a * b).sum()
    out, used = null()
    print(f"seen {s:+.3f}, {len(day)} pairs")
    print(f"a whale of the same day and another recording: mean {out.mean():+.3f}, 95% below {np.quantile(out, .95):+.3f}, as high as seen p {(1 + (out >= s).sum()) / (len(out) + 1):.4f}, {len(used)} pairs can be replaced")
    u = np.array(used)
    print(f"  the pairs that can be replaced, as they were: {(c * a * b)[u].sum() / abs(c * a * b)[u].sum():+.3f}")
    full = [d for d, n in sorted(zip(*np.unique(day, return_counts=True)), key=lambda v: -v[1])[:2]]
    k = ~np.isin(day, full)
    print(f"the two fullest days, {' and '.join(full)}, hold {1 - k.mean():.0%} of the pairs")
    v, m = (c * a * b)[k], abs(c * a * b)[k]
    u, i = np.unique(day[k], return_inverse=True)
    ci, _ = A.interval(u, np.bincount(i, v), np.bincount(i, m))
    print(f"  without them {v.sum() / m.sum():+.2f} ({ci[0]:+.2f} to {ci[1]:+.2f}), {k.sum()} pairs")
