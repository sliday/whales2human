"""Added after the score: what carries the link? Usage: python3 -I experiments/accent-one-clan/more.py S28V.xlsx

Part 1 takes the seven families of plan.md, part 2 the nine groups of the second test of T-1709.
"""
import importlib.util
import itertools
import pathlib
import sys

import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location("families", pathlib.Path(__file__).with_name("families.py"))
f = importlib.util.module_from_spec(spec)
spec.loader.exec_module(f)
FAST, SLOW = ["15", "16", "5"], ["4", "K", "P", "X"]  # neighbors in figure S3 of the paper
EC1 = ["A", "D", "F", "J", "N", "R", "S", "T", "U", "V"]  # as in T-1709


def table(q, names, seed=1):
    groups, t = f.s.halves(q[q.group.isin(names)], np.random.default_rng(seed), f.SPLITS)
    return groups, t[:, 0, 0], t[:, 0, 1]


def show(title, a, b, orders):
    real, null, p = f.test(a, b, orders)
    print(f"   {title:46} speed r {real:+.2f}  p {p:.4f}  ({len(orders)} orders)")


def everything(n):
    return [list(o) for o in itertools.permutations(range(n))]


def inside(groups):
    """Orders that deal the names only among FAST and only among SLOW."""
    out = []
    old = [groups.index(g) for g in FAST + SLOW]
    for x in itertools.permutations(old[:3]):
        for y in itertools.permutations(old[3:]):
            o = list(range(len(groups)))
            for i, j in zip(old, x + y):
                o[i] = j
            out.append(o)
    return out


def own_mean(v, groups):
    """FAST and SLOW families against the mean of their own set. Other groups are left out."""
    parts = []
    for names in (FAST, SLOW):
        w = v[:, [groups.index(g) for g in names]]
        parts.append(w - np.nanmean(w, 1, keepdims=True))
    return np.concatenate(parts, 1)


def sets(v, groups, names):
    """Mean of the groups of each set, then centered again."""
    w = np.stack([np.nanmean(v[:, [groups.index(g) for g in part]], 1) for part in names], 1)
    return w - np.nanmean(w, 1, keepdims=True)


q = f.days_table(sys.argv[1])
print("1. Seven families of clan EC2")
groups, a, b = table(q, f.EC2)
show("as planned", a, b, everything(7))
links = sorted(((f.s.link(a, b[:, o]), sorted(o[groups.index(g)] for g in FAST) == sorted(groups.index(g) for g in FAST)) for o in everything(7)), reverse=True)
print(f"   the 144 orders with the highest links: {sum(k for _, k in links[:144])} keep 5, 15 and 16 together. Lowest of them {links[143][0]:+.2f}, next order {links[144][0]:+.2f}")
show("names dealt only inside the two sets", a, b, inside(groups))
seven = FAST + SLOW
show("each set against its own mean", own_mean(a, groups), own_mean(b, groups), inside(seven))
for names in (FAST, SLOW):
    g2, x, y = table(q, names)
    show("only " + ", ".join(g2), x, y, everything(len(g2)))
for g in f.EC2:
    g2, x, y = table(q, [n for n in f.EC2 if n != g])
    show(f"without {g}", x, y, everything(6))
starts = [f.test(*table(q, f.EC2, seed)[1:], everything(7)) for seed in range(2, 12)]
print(f"   ten other random starts: r {min(r for r, _, _ in starts):+.2f} to {max(r for r, _, _ in starts):+.2f}, p {min(p for *_, p in starts):.4f} to {max(p for *_, p in starts):.4f}")

print("   planted inside the two sets: names dealt anew there, then each family moved toward its namesake by its own manner in half A at other numbers")
rng, orders = np.random.default_rng(2), inside(seven)
x, y = own_mean(a, groups), own_mean(b, groups)
count = np.isfinite(x).sum(-1, keepdims=True)
others = (np.nansum(x, -1, keepdims=True) - np.nan_to_num(x)) / np.maximum(count - np.isfinite(x), 1)
for part in (0, 1, 2, 3):
    hits, size = 0, []
    for _ in range(f.WORLDS):
        o = orders[rng.integers(len(orders))]
        new = y[:, o] + part * others
        real, null, p = f.test(x, new, orders)
        hits += p < .05
        size.append(real)
    print(f"      moved by {part} times: found {hits / f.WORLDS:.2f}, mean link {np.mean(size):+.2f}")

print("2. Nine groups of T-1709")
q9 = f.days_table(sys.argv[1], f.EC2 + ["12"], EC1)
groups, a, b = table(q9, sorted(q9.group.unique()))
rng = np.random.default_rng(1)
show("as published, random orders", a, b, [list(range(9))] + [list(rng.permutation(9)) for _ in range(5000)])
show("names dealt only inside the two sets", a, b, inside(groups))
for title, names in (("four sets: EC1, 12, fast, slow", [["EC1"], ["12"], FAST, SLOW]), ("three clans: EC1, EC2, EC3", [["EC1"], FAST + SLOW, ["12"]])):
    show(title, sets(a, groups, names), sets(b, groups, names), everything(len(names)))

print("3. Gaps longer (+) or shorter (-) than the mean of the seven, in %, by number of clicks")
m = q.groupby(["group", "n"]).speed.mean().unstack().loc[FAST + SLOW]
print("\n".join(k.rstrip() for k in (100 * (np.exp(m - m.mean()) - 1)).round(0).to_string().split("\n")))
print("   by date, mean over the numbers of clicks, own family left out of the mean it is compared with")
day = []
for (g, k), p in q.groupby(["group", "day"]):
    rest = q[q.group != g].groupby(["group", "n"]).speed.mean().groupby("n").mean()
    day.append((float((p.set_index("n").speed - rest).mean()), g, k))
for v, g, k in sorted(day):
    print(f"      {100 * (np.exp(v) - 1):+4.0f}%  {g:3} {k}")
print("4. Islands")
d = pd.read_excel(sys.argv[1], sheet_name="FULL")
d = d[d.FVUnit.astype(str).isin(f.EC2)]
islands = d.assign(day=d.Year * 10000 + d.Month * 100 + d.Day, LocName=d.LocName.fillna("not given")).groupby([d.FVUnit.astype(str), "LocName"]).day.nunique().to_string()
print("\n".join(k.rstrip() for k in islands.split("\n")))
print("5. The same rhythm made faster, or other rhythms? Gaps of the fast families against the slow ones, in %")
d = d[d.NumClicks.between(4, 10)].copy()
d["fam"], d["key"] = d.FVUnit.astype(str), d.Year * 10000 + d.Month * 100 + d.Day
for n in f.s.LENGTHS:
    g = d[d.NumClicks == n]
    x = g[[f"ICI{i}" for i in range(1, n)]].astype(float).values
    ok = (x > 0).all(1)
    g, x = g[ok], x[ok]
    rhythm, speed, fast = x / x.sum(1, keepdims=True), np.log(x.mean(1)), g.fam.isin(FAST).values
    slow_r, slow_v = rhythm[~fast], speed[~fast]
    rows = []
    for r, v, k in zip(rhythm[fast], speed[fast], g.key[fast]):
        far = np.abs(slow_r - r).max(1)
        near = np.argsort(far, kind="stable")[:5]
        rows.append((k, far[near[-1]] <= .02, v - slow_v[near].mean()))
    t = pd.DataFrame(rows, columns=["date", "matched", "gap"])
    m = t[t.matched]
    by = m.groupby("date").gap.agg(["size", "mean"])
    by = by[by["size"] >= 3]["mean"]
    plain = pd.Series(speed[fast]).groupby(g.key[fast].values).mean().mean() - pd.Series(slow_v).groupby(g.key[~fast].values).mean().mean()
    print(f"   {n} clicks: all calls {100 * (np.exp(plain) - 1):+.0f}% ({len(t)} against {len(slow_v)}); {len(m)} calls have five slow calls of the same rhythm, {100 * (np.exp(by.mean()) - 1) if len(by) else float('nan'):+.0f}%, faster on {(by < 0).sum()} of {len(by)} dates")
