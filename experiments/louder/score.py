"""Does a tagged whale call louder in company? See plan.md.

Usage: python3 -I experiments/louder/score.py LEVELS.csv --planted | --real
Needs NumPy, SciPy and pandas.
"""
import sys

import numpy as np
import pandas as pd
import scipy.stats

r = pd.read_csv(sys.argv[1]).sort_values(["tag", "clip", "on"]).reset_index(drop=True)
rng = np.random.default_rng(1)
runs = []  # one per recording: calls of the wearer in order
for (tag, clip), g in r.groupby(["tag", "clip"]):
    on, off, own, y = (g[k].values for k in ("on", "off", "wearer", "tail"))
    gap = np.r_[False, on[1:] - np.maximum.accumulate(off)[:-1] > 60]  # sw061b is one long recording with pauses
    for part in np.unique(np.cumsum(gap)):
        m = np.cumsum(gap) == part
        a, e, w, v = on[m], off[m], own[m] == 1, y[m]
        i = np.flatnonzero(w)
        if len(i) < 2:
            continue
        overlap = np.array([np.any((a[~w] < e[k]) & (e[~w] > a[k])) for k in i])
        after = np.array([np.any((e[~w] <= a[k]) & (a[k] - e[~w] < 5)) for k in i])
        before = np.array([v[~w][e[~w] <= a[k]][-1] if np.any(e[~w] <= a[k]) else np.nan for k in i])
        quiet = np.r_[a[i][1:] - e[i][:-1] >= 10, False]
        runs.append(dict(tag=tag, on=a[i], y=v[i], overlap=overlap, after=after & ~overlap, before=before, last=quiet))


def contrast(sets, name):
    """Mean over tags of (marked call minus the mean of unmarked calls within 60 s). sets: marks and calls to drop, per run."""
    got = {}
    for q, (mark, drop) in zip(runs, sets):
        y = q["y"]
        for k in np.flatnonzero(mark & np.isfinite(y)):
            near = ~mark & ~drop & np.isfinite(y) & (np.abs(q["on"] - q["on"][k]) < 60)
            near[k] = False
            if near.any():
                got.setdefault(q["tag"], []).append(y[k] - y[near].mean())
    got = {t: v for t, v in got.items() if len(v) >= 5}
    w = np.array([len(v) ** .5 for v in got.values()])
    return (np.average([np.mean(v) for v in got.values()], weights=w) if len(w) else np.nan), got


def turned(sets):
    out = []
    for mark, drop in sets:
        k = rng.integers(len(mark))
        out.append((np.roll(mark, k), np.roll(drop, k)))
    return out


none = [np.zeros(len(q["y"]), bool) for q in runs]
company = [(q["overlap"] | q["after"], n) for q, n in zip(runs, none)]
clean = [(q["after"], q["overlap"]) for q in runs]
last = [(q["last"], n) for q, n in zip(runs, none)]
if "--planted" in sys.argv:
    keep = [q["y"].copy() for q in runs]
    line = []
    for size in (0, 1, 2, 3):
        hits = 0
        for _ in range(200):
            fake = turned(company)
            for q, y, (m, _) in zip(runs, keep, fake):
                q["y"] = y + size * m
            real = contrast(fake, "")[0]
            null = np.array([contrast(turned(fake), "")[0] for _ in range(200)])
            null = null[np.isfinite(null)]
            hits += abs(real - null.mean()) > np.quantile(np.abs(null - null.mean()), 1 - .05 / 3)
        line.append(f"{size} dB found {hits / 200:.2f}")
    print("in company:", ", ".join(line))
    sys.exit()
for name, sets in (("1 in company", company), ("1 after only, overlaps dropped", clean), ("2 last before 10 s", last)):
    real, got = contrast(sets, name)
    null = np.array([contrast(turned(sets), name)[0] for _ in range(10000)])
    null = null[np.isfinite(null)]
    half = np.quantile(np.abs(null - null.mean()), .95)
    d = real - null.mean()
    print(f"{name:32} {d:+.2f} dB ({d - half:+.2f} to {d + half:+.2f})  p {(1 + np.sum(np.abs(null - null.mean()) >= abs(d))) / (1 + len(null)):.4f}  one-sided for louder {(1 + np.sum(null >= real)) / (1 + len(null)):.4f}  " + ", ".join(f"{t} {np.mean(v):+.1f} (n {len(v)})" for t, v in got.items()))


def match(levels):
    x, y = [], []
    for q, b in zip(runs, levels):
        ok = (np.diff(q["on"]) < 60) & np.isfinite(np.diff(b)) & np.isfinite(np.diff(q["y"])) & (np.diff(b) != 0)
        x += list(np.diff(b)[ok])
        y += list(np.diff(q["y"])[ok])
    return scipy.stats.spearmanr(x, y)[0], len(x)


true = [q["before"] for q in runs]
rho, n = match(true)
null = np.array([match([np.roll(b, rng.integers(len(b))) for b in true])[0] for _ in range(5000)])
print(f"3 matching the call before      rank link {rho:+.3f} (turned {null.mean():+.3f}, 95% {np.quantile(null, .025):+.3f} to {np.quantile(null, .975):+.3f})  p {(1 + np.sum(np.abs(null - null.mean()) >= abs(rho - null.mean()))) / 5001:.4f}  steps {n}")
