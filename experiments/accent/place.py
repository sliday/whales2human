"""After the scores: is it the clan, or the place and the crew?

Usage: python3 -I experiments/accent/place.py S02.csv S01.csv
1. Galapagos only, where all seven clans were met. 2. Half A from Galapagos, half B from anywhere else.
3. Without the clans whose names describe a rhythm of the last gap or evenness (PO, REG, PALI).
"""
import importlib.util
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
rng = np.random.default_rng(2)
q = s.read(sys.argv[1:3])["Pacific"]


def show(label, a, b, groups):
    every = s.orders(len(groups), rng)
    print(f"{label}: {', '.join(groups)}")
    for m, name in enumerate(s.MEASURES):
        real, null = s.link(a[:, m], b[:, m]), np.array([s.link(a[:, m], b[:, m][:, o]) for o in every])
        print(f"   {name:6} r {real:+.2f}  one-sided p {np.mean(null >= real - 1e-12):.4f} of {len(every)} orders")


home = q[q.day.str.startswith("GAL")]
days = home.groupby("group").day.nunique()
home5 = home[home.group.isin(days[days >= 5].index)]
groups, t = s.halves(home5, rng)
print("dates off Galapagos:", dict(days), "years:", {g: f"{min(d[3:7] for d in v)}-{max(d[3:7] for d in v)}" for g, v in home.groupby("group").day})
show("Galapagos only", t[:, :, 0], t[:, :, 1], groups)

away = q[~q.day.str.startswith("GAL")]
both = sorted(set(home.group) & set(away.group))


def table(d):
    out = np.stack([d[d.group == g].groupby("n")[s.MEASURES].mean().reindex(s.LENGTHS).values.T for g in both], 1)[None]
    return out - np.nanmean(out, 2, keepdims=True)


print("dates elsewhere:", away.groupby("group").day.nunique().to_dict())
show("from Galapagos to elsewhere", table(home), table(away), both)
rest = q[~q.group.isin(["PO", "REG", "PALI"])]
groups, t = s.halves(rest, rng)
show("without Plus-One, Regular and Palindrome", t[:, :, 0], t[:, :, 1], groups)
