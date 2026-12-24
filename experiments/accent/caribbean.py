"""The accent test on Caribbean units that the first test did not use. See plan-2.md.

Usage: python3 -I experiments/accent/caribbean.py S28V.xlsx --planted | --real
Needs NumPy, pandas and openpyxl.
"""
import hashlib
import importlib.util
import pathlib
import sys

import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
if hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest() != "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8":
    sys.exit("unexpected S28V version")
EC1, OTHERS = ["A", "D", "F", "J", "N", "R", "S", "T", "U", "V"], ["K", "P", "4", "5", "12", "15", "16", "18", "X"]
d = pd.read_excel(sys.argv[1], sheet_name="FULL")
d["unit"] = d.FVUnit.astype(str)
d = d[d.unit.isin(EC1 + OTHERS) & d.NumClicks.between(4, 10)].copy()
d["group"] = np.where(d.unit.isin(EC1), "EC1", d.unit)
d["day"] = d.Year.astype(str) + "-" + d.Month.astype(str) + "-" + d.Day.astype(str)
parts = []
for n in s.LENGTHS:
    g = d[d.NumClicks == n]
    x = g[[f"ICI{i}" for i in range(1, n)]].astype(float).values
    ok = (x > 0).all(1)
    g, x = g[ok], x[ok]
    parts.append(pd.DataFrame(dict(group=g.group.values, day=g.day.values, n=n, speed=np.log(x.mean(1)), last=np.log(x[:, -1] / x[:, :-1].mean(1)), first=np.log(x[:, 0] / x[:, 1:].mean(1)))))
q = pd.concat(parts).groupby(["group", "day", "n"]).agg(calls=("speed", "size"), **{m: (m, "mean") for m in s.MEASURES}).reset_index()
q = q[q.calls >= 3]
size = q.groupby("group").agg(days=("day", "nunique"), lengths=("n", "nunique"))
q = q[q.group.isin(size[(size.days >= 2) & (size.lengths >= 3)].index)]
rng = np.random.default_rng(1)
groups, t = s.halves(q, rng, 10 if "--planted" in sys.argv else 40)
every = [list(range(len(groups)))] + [list(rng.permutation(len(groups))) for _ in range(5000)]
print("groups:", ", ".join(f"{g} ({size.days[g]} dates)" for g in groups))
for m, name in enumerate(s.MEASURES):
    a, b = t[:, m, 0], t[:, m, 1]
    if "--planted" in sys.argv:
        line = []
        for part in (0, .5, 1):
            hits = 0
            for _ in range(80):
                while True:
                    o = rng.permutation(len(groups))
                    if np.all(o != np.arange(len(groups))):
                        break
                total, count = np.nansum(a, -1, keepdims=True), np.isfinite(a).sum(-1, keepdims=True)
                others = (total - np.nan_to_num(a)) / np.maximum(count - np.isfinite(a), 1)
                new = b[:, o] + part * others
                null = np.array([s.link(a, new[:, every[i]]) for i in rng.integers(1, len(every), 200)])
                hits += np.mean(null >= s.link(a, new)) < .05
            line.append(f"{part:g} found {hits / 80:.2f}")
        print(f"   {name}: moved toward the namesake by", ", ".join(line), flush=True)
        continue
    real, null = s.link(a, b), np.array([s.link(a, b[:, o]) for o in every[1:]])
    half = np.quantile(np.abs(null - null.mean()), .95)
    print(f"   {name:6} r {real:+.2f} (band {real - half:+.2f} to {real + half:+.2f}, renamed {null.mean():+.2f})  one-sided p {(1 + np.sum(null >= real - 1e-12)) / 5001:.4f}  | same length r {s.link(a, b, False):+.2f}")
