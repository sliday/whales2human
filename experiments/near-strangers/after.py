"""Checks chosen after the score, for the manner of clicking. Written apart from score.py, sharing no code.

Usage: python3 -I experiments/near-strangers/after.py S02.csv   (NumPy, pandas)
"""
import sys

import numpy as np
import pandas as pd

rng = np.random.default_rng(12)
a = pd.read_csv(sys.argv[1], low_memory=False)
a = a[(a.date.str.len() == 10) & a.clan_name.notna() & a.coda_type.notna()]
a = a[a.groupby(["clan_name", "loc", "date"]).date.transform("size") >= 10].copy()
a["t"] = pd.to_datetime(a.date)
a = a.sort_values(["clan_name", "loc", "t"]).reset_index(drop=True)
a["ep"] = a.groupby(["clan_name", "loc"]).t.transform(lambda s: (s.diff().dt.days > 3).cumsum())
a["ep"] = a.groupby(["clan_name", "loc", "ep"]).ngroup()
gaps = a[[f"ICI{i}" for i in range(1, 10)]].astype(float).where(lambda x: x > 0)
total = gaps.where(np.arange(1, 10) < a.nclicks.values[:, None]).sum(axis=1)
last = gaps.values[np.arange(len(a)), np.clip(a.nclicks.values - 2, 0, 8).astype(int)]
k = a.nclicks - 1
a["f0"], a["f1"], a["f2"] = np.log(total / k), np.log(last / ((total - last) / (k - 1))), np.log(gaps.ICI1 / ((total - gaps.ICI1) / (k - 1)))
F = ["f0", "f1", "f2"]
a = a[a.nclicks.between(4, 10) & np.isfinite(a[F]).all(axis=1)].copy()
a[F] = a[F] / a.groupby("nclicks")[F].transform("std")
clans = sorted(a.clan_name.unique())
info = a.groupby("ep").agg(clan=("clan_name", "first"), place=("loc", "first"), start=("t", "min"), end=("t", "max"))
full = pd.read_csv(sys.argv[1], low_memory=False)
full = full[(full.date.str.len() == 10) & full.clan_name.notna() & full.coda_type.notna()]
seen = full.groupby(["loc", "clan_name", "date"]).size().loc[lambda s: s >= 10].reset_index()
seen["t"] = pd.to_datetime(seen.date)


def nearest(r):
    o = seen[(seen["loc"] == r.place) & (seen.clan_name != r.clan)]
    d = np.maximum(np.maximum((r.start - o.t).dt.days, (o.t - r.end).dt.days), 0)
    return (d.min(), set(o.clan_name[d <= 3])) if len(o) else (9999, set())


info["gap"], info["who"] = zip(*[nearest(r) for r in info.itertuples()])


def closeness(by, other_places=False):
    """Per episode and clan c: mean distance to the center of c. Own center never holds the episode."""
    rows = {}
    s, n = a.groupby(["clan_name", *by])[F].sum(), a.groupby(["clan_name", *by]).size()
    for ep, g in a.groupby("ep"):
        clan, place = info.clan[ep], info.place[ep]
        out = a[(a.clan_name == clan) & ((a["loc"] == place) if other_places else (a.ep == ep))]
        os, on = out.groupby(by)[F].sum(), out.groupby(by).size()
        dist = pd.DataFrame(np.nan, g.index, clans)
        for key, q in g.groupby(by):
            key = key if len(by) > 1 else key[0]
            for c in clans:
                full_key = (c, *key) if len(by) > 1 else (c, key)
                m = n.get(full_key, 0)
                if m == 0:
                    continue
                total = s.loc[full_key].values
                if c == clan:
                    m, total = m - on[key], total - os.loc[key].values
                if m >= 10:
                    dist.loc[q.index, c] = np.linalg.norm(q[F].values - total / m, axis=1)
        rows[ep] = dist.assign(day=g.t).groupby("day").mean().mean()
    return pd.DataFrame(rows).T


def test(y, strata=("clan",), keep=None, k=4000):
    e = info.assign(y=y)
    e = e[e.y.notna() & ((e.gap <= 3) | (e.gap > 14))]
    e = e if keep is None else e[keep(e)]
    y, near, code = e.y.values.astype(float), (e.gap <= 3).values, e.groupby(list(strata)).ngroup().values
    use = [np.flatnonzero(code == c) for c in np.unique(code)]
    use = [m for m in use if 0 < near[m].sum() < len(m)]
    if not use:
        return "no pairs"
    w = np.array([min(near[m].sum(), (~near[m]).sum()) for m in use])
    go = lambda f: np.average([y[m][f(m)].mean() - y[m][~f(m)].mean() for m in use], weights=w)
    real = go(lambda m: near[m])
    fake = []
    for _ in range(k):
        mix = {m[0]: rng.permutation(near[m]) for m in use}
        fake.append(go(lambda m: mix[m[0]]))
    usual = np.sqrt(np.mean([y[m].var(ddof=1) for m in use]))
    return f"{real / usual:+.2f} usual spreads, p {(1 + np.sum(np.abs(fake) >= abs(real))) / (k + 1):.4f}  (near {sum(near[m].sum() for m in use)}, far {sum((~near[m]).sum() for m in use)})"


def own_minus(d):
    own = pd.Series({e: d.loc[e, info.clan[e]] for e in d.index})
    rest = pd.Series({e: d.loc[e, [c for c in clans if c != info.clan[e]]].mean() for e in d.index})
    return rest - own, own, rest


d = closeness(["nclicks"])
y, own, rest = own_minus(d)
print("manner again, other code     ", test(y))
print("  distance to the own clan   ", test(own))
print("  distance to the others     ", test(rest))
print("call type held               ", test(own_minus(closeness(["coda_type"]))[0]))
print("own center from other places ", test(own_minus(closeness(["nclicks"], True))[0]))
print("inside clan and place        ", test(y, ("clan", "place")))
for c in clans:
    print(f"without clan {c:16}", test(y, keep=lambda e: e.clan != c))
for p in info.place[info.gap <= 3].unique():
    print(f"without place {p:15}", test(y, keep=lambda e: e.place != p))
size = a.groupby("ep").size()
print("calls in an episode, ln      ", test(np.log(size)))
toward = []
for e in info.index[info.gap <= 3]:
    who = [c for c in info.who[e] if np.isfinite(d.loc[e, c])]
    away = [c for c in clans if c != info.clan[e] and c not in info.who[e] and np.isfinite(d.loc[e, c])]
    base = d.loc[[x for x in d.index if info.clan[x] == info.clan[e] and info.gap[x] > 14]].mean()
    if who and away and np.isfinite(base[who + away]).all():
        toward.append((d.loc[e, who] - base[who]).mean() - (d.loc[e, away] - base[away]).mean())
toward = np.array(toward)
sign = rng.choice([-1, 1], (10000, len(toward)))
print(f"moved toward the very clan nearby, more than toward the rest: {-toward.mean():+.3f} (sign flips p {(1 + np.sum(np.abs((sign * toward).mean(1)) >= abs(toward.mean()))) / 10001:.3f}, {len(toward)} episodes, {np.sum(toward < 0)} toward)")
