"""Second calculation of the T-2265 score from the plan, no code shared with score.py. Usage: check.py S19A.csv S06_DIR

Works one target at a time with plain dictionaries. Reads the table with pandas.
"""
import math
import pathlib
import sys

import numpy as np
import pandas as pd
import scipy.io
import scipy.stats

t = pd.read_csv(sys.argv[1], low_memory=False)
t = t[(t.Focal == 1) & (t.nClicks >= 3) & ~((t.Tag == "sw106a") & (t.TsTo >= 30625))]
gaps = [[float(v) for v in r[: min(int(n), 41) - 1]] for r, n in zip(t[[f"ICI{i}" for i in range(1, 41)]].fillna(0).values, t.nClicks)]
t = t[["Tag", "REC", "Name", "TsTo"]].assign(gaps=gaps)
t = t[[min(g) > 0 for g in t.gaps]].sort_values(["Tag", "TsTo"], kind="stable").reset_index(drop=True)
t["day"] = t.Tag.str[:5]


def form(g):
    if len(g) >= 10:
        return "long"
    if max(g) / min(g) < 1.5:
        return (len(g),)
    return tuple(math.log(x) > (math.log(max(g)) + math.log(min(g))) / 2 for x in g)


t["form"] = [form(g) for g in t.gaps]
seen = {}
for f in pathlib.Path(sys.argv[2]).glob("*.mat"):
    m = scipy.io.loadmat(f)
    seen["sw" + f.name.split("_")[1].split("prh")[0].lstrip("0")] = (m["p"].squeeze(), m["pitch"].squeeze(), float(m["fs"].squeeze()))
where = []
for tag, s in zip(t.Tag, t.TsTo):
    p, tilt, fs = seen["sw" + tag[2:].lstrip("0")]
    now, before = int(s * fs), int(s * fs) - int(10 * fs)
    rate, angle = p[now] - p[before], np.nanmedian(tilt[before:now + 1]) * 180 / math.pi
    where.append("D" if rate > 5 and angle < -45 else "U" if rate < -5 and angle > 45 else "S" if p[now] < 30 else "B")
t["where"] = where
# one coda credited to two wearers on a day
twice = set()
for _, g in t.groupby("day"):
    tags = sorted(g.Tag.unique())
    for x in tags:
        for y in tags:
            if x < y:
                hit = [(i, j, t.TsTo[j] - t.TsTo[i]) for i in g.index[g.Tag == x] for j in g.index[g.Tag == y]
                       if len(t.gaps[i]) == len(t.gaps[j]) and np.max(np.abs(np.subtract(t.gaps[i], t.gaps[j]))) < .003]
                near = [[h for h in hit if abs(h[2] - k[2]) < 3] for k in hit]
                if near and len(max(near, key=len)) >= 3:
                    twice |= {i for h in max(near, key=len) for i in h[:2]}
few = t.form.value_counts()
t["form"] = [f if few[f] >= 10 else "rare" for f in t.form]
forms, days_all = sorted(set(t.form), key=str), sorted(t.day.unique())
goal = [(i, list(g.index[:k])) for _, g in t.groupby(["Tag", "REC"], sort=False) for k, i in enumerate(g.index) if k >= 2 and i not in twice]
n = pd.Series([t.day[i] for i, _ in goal]).value_counts()
days = sorted(d for d in n.index if n[d] >= 15)
goal = [(i, h) for i, h in goal if t.day[i] in days]
counts = {(d, w): np.array([((t.day == d) & (t["where"] == w) & np.array([f == k for f in t.form])).sum() for k in forms], float) for d in days_all for w in "DUSB"}
number = {f: k for k, f in enumerate(forms)}
code, W, T = np.array([number[f] for f in t.form]), t["where"].values, t.TsTo.values

grid = [(tau, floor, lam) for tau in (5, 20, 80, 320, math.inf) for floor in (0, .1, .3) for lam in (1, .3, .1, 0)]
betas, old = np.array([.05, .2, .8, 1.6, 3.2]), (0, .1, .3, 1)


def prior(skip, w, kappa, known):
    use = [d for d in days_all if d not in skip]
    level = [sum(counts[d, v] for v in "DUSB") + .5 for d in use]
    mix = sum(v / v.sum() for v in level) / len(level)
    if not known:
        return mix
    c = sum(counts[d, w] for d in use)
    return (c + kappa * mix) / (c.sum() + kappa)


def run(known):
    g = grid if known else [x for x in grid if x[2] == 1]
    cache, cost = {}, {}
    total = np.zeros((len(days), len(days), 4, len(g), 5, 2))   # held out, day, older weight, grid, beta, kappa
    for i, h in goal:
        h = np.array(h)
        age, other, same = T[i] - T[h], W[h] != W[i], code[h] == code[i]
        b = days.index(t.day[i])
        H = np.zeros((4, len(g), 2))
        for y, (tau, floor, lam) in enumerate(g):
            w = floor + (1 - floor) * np.exp(-age / tau)
            if known:
                w = np.where(other, lam * w, w)
            for x, o in enumerate(old):
                v = np.append(w[:-1] * o, w[-1])
                H[x, y] = v[same].sum(), v.sum()
        for a, out in enumerate(days):
            for z, kappa in enumerate((5, 50)):
                key = (out, t.day[i], W[i], kappa)
                if key not in cache:
                    cache[key] = prior({out, t.day[i]}, W[i], kappa, known)
                p = (betas * cache[key][code[i]] + H[..., :1]) / (betas + H[..., 1:])
                total[a, b, ..., z] -= np.log2(p)
    total /= np.array([n[d] for d in days])[None, :, None, None, None, None]
    out = []
    for a in range(len(days)):
        rest = np.delete(total[a], a, 0).mean(0)
        base = np.unravel_index(rest[0].argmin(), rest[0].shape)
        full = np.unravel_index(rest.argmin(), rest.shape)
        out.append((total[a, a, 0][base], total[a, a][full]))
    return np.array(out)


print(len(goal), "targets,", len(days), "days,", len(twice), "credited twice")
for known in (False, True):
    r = run(known)
    d = r[:, 0] - r[:, 1]
    lo, hi = scipy.stats.t.interval(.95, len(d) - 1, d.mean(), scipy.stats.sem(d))
    print("with phase:" if known else "without phase:", f"{r[:, 0].mean():.4f} and {r[:, 1].mean():.4f} bits, gain {d.mean():+.4f} [{lo:+.4f}, {hi:+.4f}], {(d > 0).sum()}/{len(d)} days")
