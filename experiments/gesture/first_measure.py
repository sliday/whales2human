"""After review: the measure frozen first, calls credited to two wearers left out, and the posture of the types between bouts. Usage: first_measure.py S19A.csv S06_DIR S06_NEW_DIR

The first measure of the plan was replaced before the score, since it had little power. Its result is shown here beside the other.
"""
import csv
import importlib.util
import pathlib
import re
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
rng = np.random.default_rng(1)


def tie(types, v):
    """share of the scatter of posture in a bout that goes with the type, slow drift (a line in the order of the calls) taken out"""
    n = len(v)
    X = np.column_stack([np.ones(n), np.arange(n)])
    v = v - X @ np.linalg.lstsq(X, v, rcond=None)[0]
    b = sum((types == k).sum() * (v[types == k].mean(0) ** 2).sum() for k in np.unique(types))
    return b, (v ** 2).sum()


def share(bouts, shift=False):
    b = w = 0
    for _, _, k, v in bouts:
        if shift:
            k = np.roll(k, rng.integers(1, len(k)))
        x, y = tie(k, v)
        b, w = b + x, w + y
    return b / w


B = s.load()
x, z = share(B), np.array([share(B, True) for _ in range(5000)])
print(f"the measure frozen first: {100 * x:.1f}% of the scatter of posture in a bout lies between types, types moved round {100 * z.mean():.1f}%, one-sided p {(1 + (z >= x).sum()) / 5001:.3f}")
# one call credited to two wearers: on two tags of one day, the same number of clicks, all gaps alike within 3 ms, at the commonest offset of the clocks
rows = {}
with open(sys.argv[1]) as f:
    r = csv.reader(f)
    head = next(r)
    n, g = head.index("nClicks"), head.index("ICI1")
    for q in r:
        if q[4] == "1.0":
            rows.setdefault(q[0][2:].lstrip("0"), []).append((float(q[1]), int(float(q[n])), np.array([float(e or 0) for e in q[g:g + 12]])))
double = set()
for a in rows:
    for b in rows:
        if a < b and a[:-1] == b[:-1]:
            m = [(x, y, y - x) for x, k, u in rows[a] for y, l, v in rows[b] if k == l and np.abs(u - v).max() < .003]
            if m:
                off = np.array([d for *_, d in m])
                best = max(off, key=lambda d: (np.abs(off - d) < 3).sum())
                for x, y, d in m:
                    if abs(d - best) < 3 and (np.abs(off - best) < 3).sum() >= 3:
                        double |= {(a, round(x, 3)), (b, round(y, 3))}
C, lost = [], 0
for t, a, k, v in B:
    keep = np.array([(t, round(e, 3)) not in double for e in a])
    lost += (~keep).sum()
    if keep.sum() >= 6 and len(set(k[keep])) >= 2:
        C.append((t, a[keep], k[keep], v[keep]))
x, z = s.total(C), np.array([s.total(C, True) for _ in range(5000)])
print(f"{lost} calls credited to two wearers left out: {sum(len(k) for _, _, k, _ in C)} calls, posture changes by {100 * (np.exp(x) - 1):+.0f}% more when the type changes, one-sided p {(1 + (z >= x).sum()) / 5001:.3f}")
k, v = np.concatenate([k for *_, k, _ in B]), np.concatenate([v for *_, v in B])
tilt = np.degrees(np.arcsin(np.clip(v[:, 0], -1, 1)))
print("tilt of the nose at the call, all bouts together: " + ", ".join(f"{q} {np.median(tilt[k == q]):+.0f} degrees ({(k == q).sum()}, steeper than 45 down {(tilt[k == q] < -45).sum()})" for q in ("1+1+3", "5R1")))
ch = [(a, b) for *_, q, _ in B for a, b in zip(q, q[1:]) if a != b]
print(f"changes of type from call to call {len(ch)}, between 1+1+3 and 5R1 {sum(set(c) == {'1+1+3', '5R1'} for c in ch)}")
