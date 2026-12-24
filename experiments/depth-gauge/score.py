"""Does the tempo of one type of call change with the depth of the caller? See plan.md.

Usage: python3 -I score.py S19A.csv S06_DIR S06_NEW_DIR --planted | --real      (NumPy, SciPy)
"""
import collections
import csv
import glob
import itertools
import re
import sys

import numpy as np
import scipy.io

rng = np.random.default_rng(1)


def load():
    """runs: (type, way, tag, seconds, depth, log length)"""
    calls = collections.defaultdict(list)
    with open(sys.argv[1]) as f:
        r = csv.reader(f)
        head = next(r)
        n, g = head.index("nClicks"), head.index("ICI1")
        for x in r:
            t = x[0][2:].lstrip("0")
            if x[4] == "1.0" and not (t == "106a" and float(x[1]) > 30625):
                calls[t].append((float(x[1]), x[3], int(float(x[n])), np.array([float(e or 0) for e in x[g:g + 12]])))
    double = set()
    for a in calls:
        for b in calls:
            if a < b and a[:-1] == b[:-1]:
                m = [(i, j, y[0] - x[0]) for i, x in enumerate(calls[a]) for j, y in enumerate(calls[b]) if x[2] == y[2] and np.abs(x[3] - y[3]).max() < .003]
                o = np.array([d for *_, d in m])
                if len(o):
                    best = max(o, key=lambda d: (np.abs(o - d) < 3).sum())
                    if (np.abs(o - best) < 3).sum() >= 3:
                        for i, j, d in m:
                            if abs(d - best) < 3:
                                double |= {(a, i), (b, j)}
    runs = collections.defaultdict(list)
    for f in sorted(glob.glob(sys.argv[2] + "/sw*prh*.mat") + glob.glob(sys.argv[3] + "/sw*prh*.mat")):
        t = re.search(r"sw\d\d_(\d+[a-z])", f)[1].lstrip("0")
        if t not in calls:
            continue
        m = scipy.io.loadmat(f, variable_names=["p", "fs"])
        fs = float(m["fs"].squeeze())
        z = np.nan_to_num(m["p"].ravel())
        dive, w = np.cumsum(np.r_[0, np.diff((z > 10).astype(int)) == 1]), int(10 * fs)
        for i, (s, k, _, q) in enumerate(calls[t]):
            j = int(s * fs)
            if (t, i) in double or k not in ("5R1", "1+1+3") or j < w or j + w >= len(z) or z[j] < 10:
                continue
            v = (z[j + w] - z[j - w]) / 20
            if abs(v) >= .3:
                runs[k, "down" if v > 0 else "up", t, dive[j]].append((s, z[j], np.log(q[:4].sum())))
    return [(k, way, t, *np.array(sorted(v)).T) for (k, way, t, _), v in runs.items() if len(v) >= 4 and np.ptp([x[1] for x in v]) >= 30]


def pooled(runs, y=None):
    """slope on depth for each date, percent for 100 m, and the weight of the date"""
    d = collections.defaultdict(lambda: [0, 0])
    for i, (_, _, t, _, z, q) in enumerate(runs):
        c = z - z.mean()
        d[t[:-1]][0] += c @ (q if y is None else y[i])
        d[t[:-1]][1] += c @ c
    return {k: 1e4 * a / b for k, (a, b) in d.items()}, {k: b for k, (_, b) in d.items()}


def vote(runs, y=None):
    s, w = pooled(runs, y)
    s, w = np.array(list(s.values())), np.array(list(w.values()))
    w = np.sqrt(w)  # dates differ among themselves too, so a long date does not count in full
    m = (s * w).sum() / w.sum()
    if len(s) <= 14:
        f = np.array(list(itertools.product((-1, 1), repeat=len(s))))
    else:
        f = rng.choice((-1, 1), (20000, len(s)))
    z = (f * s * w).sum(1) / w.sum()
    k = rng.integers(len(s), size=(4000, len(s)))
    b = (s[k] * w[k]).sum(1) / w[k].sum(1)
    return m, np.quantile(b, .025), np.quantile(b, .975), np.mean(np.abs(z) >= abs(m) - 1e-12), s


if __name__ == "__main__":
    R = load()
    sets = {(k, w): [r for r in R if r[0] == k and r[1] == w] for k in ("5R1", "1+1+3") for w in ("down", "up")}
    for (k, w), v in sets.items():
        if v:
            print(f"{k} going {w}: {len(v)} runs, {sum(len(r[3]) for r in v)} calls, {len({r[2] for r in v})} tags, {len({r[2][:-1] for r in v})} dates; depth {np.median([r[4].min() for r in v]):.0f} to {np.median([r[4].max() for r in v]):.0f} m in the median run; spread of the length in a run {100 * np.median([r[5].std(ddof=1) for r in v]):.1f}%")
    if "--planted" in sys.argv:
        for key in (("5R1", "down"), ("1+1+3", "down"), ("1+1+3", "up")):
            v = sets[key]
            if len({r[2][:-1] for r in v}) < 5:
                print(key, "too few dates")
                continue
            print(f"{key[0]} going {key[1]}, slope planted: " + ", ".join(f"{e}% for 100 m found in {np.mean([vote(v, [rng.permutation(r[5]) + e / 1e4 * r[4] for r in v])[3] < .05 for _ in range(300)]) * 100:.0f}%" for e in (0, 1, 2, 3, 5)))
    if "--real" in sys.argv:
        for key, v in sets.items():
            if len({r[2][:-1] for r in v}) >= 2:
                m, lo, hi, p, s = vote(v)
                print(f"{key[0]} going {key[1]}: length changes by {m:+.1f}% for each 100 m deeper (95% over dates {lo:+.1f} to {hi:+.1f}), dates {len(s)}, above zero {(s > 0).sum()}, two-sided p {p:.4f}")
                a, b = pooled(v)
                print("      by date, slope and weight (root of the sum of squared depth differences, km): " + ", ".join(f"{k} {a[k]:+.1f} ({np.sqrt(b[k]) / 1000:.2f})" for k in a))
                print("      " + ", ".join(f"{r[2]} {1e4 * ((r[4] - r[4].mean()) @ r[5]) / ((r[4] - r[4].mean()) ** 2).sum():+.1f} ({len(r[3])})" for r in v))
