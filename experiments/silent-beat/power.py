"""After review: what does a kept beat look like under the conditions of the vote? Usage: power.py clall.txt

score.py drew the kept beat from all unbroken clicking. The vote uses only pauses after a late click, with eight even gaps
before and a usual gap of 0.2 to 2.5 s. Here the same holds for the unbroken clicking: the clock starts at a late click.
"""
import importlib.util
import pathlib
import sys

import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
rng = np.random.default_rng(8)
kept, R, W = {n: [] for n in range(3, 12)}, [], []
for k, q in pd.read_csv(sys.argv[1], sep=" ").groupby("tag"):
    if len(q) < 60:
        continue
    t = np.sort(q.sss.values)
    r, late, _ = s.pauses(t)
    m = (late > s.LATE) & (r >= s.LO) & (r < s.HI)
    R.append(r[m]), W.append(np.full(m.sum(), k))
    g = np.diff(t)
    roll = lambda a, b: pd.Series(g).rolling(a).median().shift(b).values
    u = roll(6, 1)
    even = np.abs(np.log(g / u)) < .5
    before = pd.Series(even.astype(float)).rolling(8).sum().shift(1).values == 8
    lag = np.r_[np.nan, g[:-1]] / roll(6, 2)
    ok = (g >= .2) & (g <= 2.5)
    # click i is late, as before a pause, but the clicking goes on: gaps i to i + 10 are regular
    run = np.zeros(len(g), bool)
    run[: len(g) - 10] = np.convolve(ok.astype(float), np.ones(11), "valid") == 11
    i = np.flatnonzero(before & (lag > s.LATE) & (u > .2) & (u < 2.5) & run)
    for n in kept:
        kept[n].append((t[i + n] - t[i]) / u[i])
kept = {n: np.concatenate(v) for n, v in kept.items()}
R, W = np.concatenate(R), np.concatenate(W)
COS = np.array([0, 0, 0] + [np.cos(2 * np.pi * kept[n]).mean() for n in range(3, 12)])
print("mean cosine n gaps on, clicking goes on after a late click: " + ", ".join(f"{n} {np.cos(2 * np.pi * v).mean():+.2f}" for n, v in kept.items()) + f" ({len(kept[3])} places)")
near = np.clip(np.round(R), 3, 11).astype(int)
top = COS[near].mean()
print(f"weighted to the lengths of the {len(R)} pauses: {top:+.3f} if the beat were kept in every one")
v, p, se = s.test(R, W, s.LO, s.HI)
print(f"found {v:+.3f} (error {se:.3f}), upper end {v + 1.96 * se:+.3f}, that is {100 * (v + 1.96 * se) / top:.0f}% of a beat kept always")
for lo, hi in ((3.5, 5.5), (5.5, 7.5), (7.5, 10.5)):
    m = (R >= lo) & (R < hi)
    x = COS[near[m]].mean()
    c = np.cos(2 * np.pi * R[m])
    print(f"   pauses of {lo} to {hi}: {m.sum()}, kept beat would give {x:+.2f}, found {c.mean():+.3f} (error {c.std() / np.sqrt(m.sum()):.3f})")
for share in (0, .2, .5, 1.):
    hit = 0
    for _ in range(100):
        q = R * np.exp(rng.uniform(-.2, .2, len(R)))
        m = rng.random(len(q)) < share
        n = np.clip(np.round(q), 3, 11).astype(int)
        q[m] = [rng.choice(kept[a]) for a in n[m]]
        ok = (q >= s.LO) & (q < s.HI)
        hit += s.test(q[ok], W[ok], s.LO, s.HI, 400)[1] < .025
    print(f"beat kept in {100 * share:.0f}% of pauses: found in {hit}% of made-up sets", flush=True)
