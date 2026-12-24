"""Do families of one clan off Greece have accents of their own? See plan-3.md.

Usage: python3 -I experiments/accent/greece.py S782M.csv S02.csv S01.csv --planted | --real
Needs NumPy and pandas. S02 and S01 are read for the units off Dominica of the first test.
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
if hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest() != "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71":
    sys.exit("unexpected S782M version")
d = pd.read_csv(sys.argv[1], low_memory=False)
d = d[(d.codacontam == "clean") & (d.dialectname == "fast") & (d["loc"] == "HEL") & d.socunit.notna() & ~d.socunit.astype(str).str.contains("UNK")]
d = d.drop(columns="day").rename(columns={"nclicks": "NumClicks", "socunit": "group", "date": "day"})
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
if "--real" in sys.argv:
    dom, u = s.halves(s.read(sys.argv[2:4])["Dominica"], rng)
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
    c, e = u[:, m, 0], u[:, m, 1]
    w = np.array([len(groups), len(dom)]) / (len(groups) + len(dom))
    both, fake = w @ [real, s.link(c, e)], w[0] * null + w[1] * np.array([s.link(c, e[:, rng.permutation(len(dom))]) for _ in range(5000)])
    print(f"          with the {len(dom)} units off Dominica {both:+.2f} (band {both - np.quantile(np.abs(fake), .95):+.2f} to {both + np.quantile(np.abs(fake), .95):+.2f})  one-sided p {(1 + np.sum(fake >= both)) / 5001:.4f}")
