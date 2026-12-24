"""After the third score: are pauses after a late click another kind than abrupt ones? Exploration. Usage: kinds.py clall.txt"""
import sys

import numpy as np
import pandas as pd

d = pd.read_csv(sys.argv[1], sep=" ", index_col=None).sort_values(["tag", "sss"])
rng, rows = np.random.default_rng(3), []
for tag, q in d.groupby("tag"):
    t, z = q.sss.values, q.z.values
    g = np.diff(t)
    n = len(g)
    ok = (g >= .2) & (g <= 2.5)
    run = np.arange(n) - np.maximum.accumulate(np.where(ok, -1, np.arange(n)))
    e = np.flatnonzero((g >= 3) & (np.r_[0, run[:-1]] >= 21))
    e = e[(e > 25) & (e < n - 25)]
    last = np.log(g[e - 1] / np.median(np.stack([g[e - k] for k in range(2, 7)]), 0))
    fast = np.array([(g[i + 1:i + 21] < .2).any() for i in e])  # a buzz soon after the pause
    before = np.median(np.stack([g[e - k] for k in range(2, 12)]), 0)
    # the first ten usual gaps after the pause, if they come at once
    good = np.stack([ok[e + k] for k in range(1, 11)]).all(0)
    after = np.where(good, np.median(np.stack([g[e + k] for k in range(1, 11)]), 0), np.nan)
    rows.append(pd.DataFrame(dict(tag=tag, late=(last > np.log(1.05)) & (last < np.log(1.4)), even=np.abs(last) < np.log(1.02), pause=g[e], length=run[e - 1], depth=z[e], fast=fast,
                                  faster=np.log(after / before), sink=(z[e + 1] - z[e]) / g[e])))
r = pd.concat(rows)
r = r[r.late | r.even]
r["ln_pause"], r["ln_length"], r["long"] = np.log(r.pause), np.log(r.length), r.pause > 20
print(f"pauses after a late click {r.late.sum()}, after an even one {r.even.sum()}; medians: pause {r[r.late].pause.median():.1f} and {r[r.even].pause.median():.1f} s, series {r[r.late].length.median():.0f} and {r[r.even].length.median():.0f} clicks, depth {r[r.late].depth.median():.0f} and {r[r.even].depth.median():.0f} m")
for k, label, ratio in (("ln_pause", "length of the pause", True), ("ln_length", "length of the series before", True), ("depth", "depth, m", False), ("long", "pauses over 20 s, share", False), ("fast", "a buzz within 20 clicks after, share", False), ("faster", "gap after the pause over the gap before", True), ("sink", "sinking during the pause, m/s", False)):
    v = r.groupby(["tag", "late"])[k].mean().unstack().dropna()
    x = (v[True] - v[False]).values
    b = [rng.choice(x, len(x)).mean() for _ in range(4000)]
    f = (lambda y: f"{100 * (np.exp(y) - 1):+.1f}%") if ratio else (lambda y: f"{y:+.3f}")
    print(f"   {label:42} late minus even: {f(x.mean())} ({f(np.quantile(b, .025))} to {f(np.quantile(b, .975))}), above zero in {(x > 0).sum()} of {len(x)} tags; mean after even {v[False].mean():.3f}")
