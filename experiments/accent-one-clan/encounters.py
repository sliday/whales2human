"""After the review of siriusfreak: days of one encounter taken as one date, other deals of the dates, EC1 without
family A, and how often the rule of plan-2.md errs. Unplanned.

Usage: python3 -I experiments/accent-one-clan/encounters.py S28V.xlsx
Needs NumPy, pandas and openpyxl.
"""
import functools
import importlib.util
import itertools
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("families", pathlib.Path(__file__).with_name("families.py"))
f = importlib.util.module_from_spec(spec)
spec.loader.exec_module(f)
f.pd.read_excel = functools.lru_cache(None)(f.pd.read_excel)      # the workbook is read once
FAST = {"5", "15", "16"}
# Table S3 of the supplement gives April 24-25 2008 for P and June 2-3 2012 for K as one entry each.
ONE = {("P", "2008-04-25"): "2008-04-24", ("K", "2012-06-03"): "2012-06-02"}
OTHER_DEALS = 20


def joined(q):
    """The two days of an encounter as one date, each day weighted by its calls."""
    q = q.assign(day=[ONE.get(k, k[1]) for k in zip(q.group, q.day)])
    for m in f.s.MEASURES:
        q[m] = q[m] * q.calls
    q = q.groupby(["group", "day", "n"])[["calls", *f.s.MEASURES]].sum().reset_index()
    for m in f.s.MEASURES:
        q[m] = q[m] / q.calls
    return q


def halves(q, seed):
    """Speed only, the same deals as halves() of T-1709, from one table of dates by numbers of clicks per group."""
    rng, groups = np.random.default_rng(seed), sorted(q.group.unique())
    tables = [q[q.group == g].pivot(index="day", columns="n", values="speed").reindex(q[q.group == g].day.unique()).reindex(columns=f.s.LENGTHS).values for g in groups]
    out = np.full((f.SPLITS, 2, len(groups), len(f.s.LENGTHS)), np.nan)
    for k in range(f.SPLITS):
        for i, v in enumerate(tables):
            o = rng.permutation(len(v))
            for h in (0, 1):
                out[k, h, i] = np.nanmean(v[o[h::2]], 0)
    out -= np.nanmean(out, 2, keepdims=True)
    return groups, out[:, 0], out[:, 1]


def links(a, b, orders):
    """The link of T-1709 for many orders at once: its three sums are added up over pairs of groups."""
    x, y, fa, fb = np.nan_to_num(a), np.nan_to_num(b), np.isfinite(a) * 1.0, np.isfinite(b) * 1.0
    other = 1 - np.eye(a.shape[-1])
    xy, xx, yy = (np.einsum("sgi,ij,shj->sgh", u, other, v) for u, v in ((x, y), (x * x, fb), (fa, y * y)))
    o, g = np.array(orders), np.arange(a.shape[1])
    xy, xx, yy = (m[:, g, o].sum(-1) for m in (xy, xx, yy))
    return (xy / np.sqrt(xx * yy)).mean(0)


def score(q, seed):
    groups, a, b = halves(q, seed)
    orders = [list(o) for o in itertools.permutations(range(len(groups)))]
    real, null = f.s.link(a, b), links(a, b, orders)
    assert abs(null[0] - real) < 1e-12 and abs(null[-1] - f.s.link(a, b[:, orders[-1]])) < 1e-12
    return groups, orders, real, null, np.mean(null >= real - 1e-12)


def line(title, q, seed=1):
    groups, orders, real, null, p = score(q, seed)
    print(f"{title:58} r {real:+.2f}  p {p:.4f}  ({len(groups)} groups, {len(orders)} orders)", flush=True)


q = f.days_table(sys.argv[1])
j = joined(q)
g, t = f.s.halves(q, np.random.default_rng(1), 5)
f.SPLITS, keep = 5, f.SPLITS
assert np.allclose(t[:, 0, 0], halves(q, 1)[1], equal_nan=True) and np.allclose(t[:, 0, 1], halves(q, 1)[2], equal_nan=True)
f.SPLITS = keep
print("1. Days of one encounter as one date")
print("   dates:", ", ".join(f"{g} {n}" for g, n in j.groupby("group").day.nunique().items()))
line("   as planned, 21 dates", q)
line("   two pairs of days joined, 19 dates", j)

print("2. Other deals of the dates into halves, random starts 1 to", OTHER_DEALS)
rank, ps = [], []
for seed in range(1, OTHER_DEALS + 1):
    groups, orders, real, null, p = score(q, seed)
    keep = np.array([{groups[k] for i, k in enumerate(o) if groups[i] in FAST} == FAST for o in orders])
    rank.append(int((null[keep] >= real - 1e-12).sum()))
    ps.append(p)
print(f"   p {min(ps):.4f} to {max(ps):.4f}. Place of the true order among the 144 that keep the sets: {min(rank)} to {max(rank)}, by start: {' '.join(map(str, rank))}")
for g in sorted(q.group.unique()):
    p = [score(q[q.group != g], seed)[4] for seed in range(1, OTHER_DEALS + 1)]
    print(f"   without {g:3} p {min(p):.3f} to {max(p):.3f}, below .05 in {sum(x < .05 for x in p)} of {OTHER_DEALS}")

print("3. T-1709 with EC1 as one group, with and without family A")
EC1 = ["A", "D", "F", "J", "N", "R", "S", "T", "U", "V"]
for title, merge in (("   EC1 of ten families", EC1), ("   EC1 without A", EC1[1:])):
    t = f.days_table(sys.argv[1], [*f.EC2, "12"], merge)
    groups, a, b = halves(t, 1)
    rng = np.random.default_rng(2)
    orders = [list(rng.permutation(len(groups))) for _ in range(5000)]
    real, null = f.s.link(a, b), links(a, b, orders)
    print(f"{title:58} r {real:+.2f}  p {(1 + (null >= real - 1e-12).sum()) / 5001:.4f}  ({len(groups)} groups, 5000 random orders)")

print("4. How often two or more of six dates lie between, if each does so alone at this rate")
for title, rate in (("two tempos, rate of the known days, 2 of 21", 2 / 21), ("one even spread from -1.5 to +2", 1 / 3.5)):
    print(f"   {title}: {1 - (1 - rate) ** 6 - 6 * rate * (1 - rate) ** 5:.3f}")
