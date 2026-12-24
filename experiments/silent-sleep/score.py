"""Is anybody heard while a sperm whale rests? Usage: python3 -I score.py S19A.csv S06_DIR      (NumPy, pandas, SciPy)

Rests by experiments/asleep/rest.py: upright, 2 to 40 m deep, pieces under 3 minutes dropped, the others joined over 2 minutes, 5 minutes or more.
Calls: all rows of S19A, of the wearer and of others. Only time on the whale (deployments.csv), 2 to 40 m deep, where a tag hears.
Chance: the calls of a tag are moved round together against its shallow time, so that talks stay whole. How often does no call fall into a rest?
"""
import csv
import importlib.util
import pathlib
import sys

import numpy as np
import pandas as pd
from scipy.stats import chi2

here = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("rest", here / "asleep" / "rest.py")
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)
d = pd.read_csv(sys.argv[1])
worn = {r["tag"].split("_")[1]: (float(r["on_whale_s"]), float(r["off_whale_s"])) for r in csv.DictReader(open(here / "behaviour-labels" / "deployments.csv"))}
none, total, minutes = {}, np.zeros(3), 0
for tag in sorted(d.Tag.unique()):
    try:
        p, q = R.load(R.find(sys.argv[2], tag))
    except StopIteration:
        continue
    key = tag[2:] if tag[2:] in worn else tag[2:].zfill(4)
    a, b = worn[key]
    r = R.rests(p, q)
    r = r[(r.end - r.start >= 300) & (r.end < b)]
    if not len(r):
        continue
    rest = np.zeros(len(p), bool)
    for x in r.itertuples():
        rest[x.start:x.end] = True
    on = np.zeros(len(p), bool)
    on[int(a):int(b)] = True
    shallow = np.flatnonzero(on & (p > 2) & (p < 40))
    c = d[(d.Tag == tag) & (d.TsTo < b)]
    t = c.TsTo.values.astype(int)
    k = np.searchsorted(shallow, t)
    ok = k < len(shallow)
    ok[ok] &= np.abs(shallow[k[ok]] - t[ok]) <= 2
    k, m = k[ok], rest[shallow]
    z = np.array([m[(k + h) % len(m)].sum() for h in range(0, len(m), 5)])
    others = int(rest[t[c.Focal.values != 1]].sum())
    print(f"{tag} ({c.Date.iloc[0][:5] if len(c) else '-'}): {len(r)} rests, {rest.sum() / 60:.0f} min of {len(m) / 60:.0f} shallow; calls between 2 and 40 m {len(k)}, in rests {m[k].sum()} (of others {others}), on average after moving round {z.mean():.0f}, none in {100 * np.mean(z == 0):.1f}% of the moves")
    total += (len(k), m[k].sum(), z.mean())
    minutes += rest.sum() / 60
    if len(k) >= 20:
        day = tag[:-1]
        none[day] = max(none.get(day, 0), np.mean(z == 0))
    # gaps round each run of rests, runs are parted by 30 minutes
    runs = []
    for x in r.itertuples():
        if runs and x.start - runs[-1][1] < 1800:
            runs[-1][1], runs[-1][2] = x.end, runs[-1][2] + 1
        else:
            runs.append([x.start, x.end, 1])
    for s, e, n in runs:
        last, first = t[t < s], t[t > e]
        inside = int(((t > s) & (t < e)).sum())
        print(f"     {n} rests from {s} to {e} s: last call {(s - last.max()) / 60 if len(last) else np.nan:.0f} min before, first {(first.min() - e) / 60 if len(first) else np.nan:.0f} min after, {inside} calls at the breaths between rests ({((e - s) - rest[s:e].sum()) / 60:.0f} min)")
print(f"all tags: {minutes:.0f} min of rest, {total[1]:.0f} calls in it, {total[2]:.0f} expected")
v = np.array(list(none.values()))
print("one value for each date with 20 calls or more, the weaker tag of a pair:", ", ".join(f"{k} {x:.3f}" for k, x in none.items()), f"| together by Fisher's method p {chi2.sf(-2 * np.log(v).sum(), 2 * len(v)):.1e}")
