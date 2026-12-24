"""After the score: the beat of the clicks before the late one, and any fixed place on the beat. Usage: grid.py clall.txt"""
import importlib.util
import pathlib
import sys

import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
rng = np.random.default_rng(2)
R, W, L = [], [], []
for k, q in pd.read_csv(sys.argv[1], sep=" ").groupby("tag"):
    if len(q) < 60:
        continue
    r, late, _ = s.pauses(q.sss.values)
    R.append(r), L.append(late), W.append(np.full(len(r), k))
R, L, W = map(np.concatenate, (R, L, W))
ok = (L > s.LATE) & np.isfinite(L)
grid = R + L  # from the click before the last one, in usual gaps (the last gap is `late` usual gaps long)
for word, r in (("from the last click", R), ("from the click before it", grid)):
    m = ok & (r >= 3.5) & (r < 10.5)
    v, p, se = s.test(r[m], W[m], 3.5, 10.5)
    print(f"{word}: {m.sum()} pauses, mean cosine {v:+.3f} (error {se:.3f}), one-sided p {p:.3f}")
    z = np.exp(2j * np.pi * r[m])
    by = pd.Series(z).groupby(W[m]).sum().values
    turn = np.exp(2j * np.pi * rng.random((4000, len(by))))
    print(f"   any fixed place on the beat: length of the mean {abs(z.mean()):.3f}, whales turned at random {np.mean(np.abs(turn @ by)) / m.sum():.3f}, p {np.mean(np.abs(turn @ by) >= abs(by.sum())):.3f}")
for lo in range(3, 10):
    m = ok & (R >= lo + .5) & (R < lo + 1.5)
    print(f"   {lo + .5} to {lo + 1.5} gaps: {m.sum()} pauses, on the beat (within a quarter) {100 * np.mean(np.abs((R[m] + .5) % 1 - .5) < .25):.0f}%")
print("the beat of the click before the last one, apart:")
sea = pd.read_csv(sys.argv[2], sep=r"\s+").set_index("tag").location.to_dict() if len(sys.argv) > 2 else {}
base = (grid >= 3.5) & (grid < 10.5)
cuts = [("last click late by 5 to 15%", (L > 1.05) & (L <= 1.15)), ("late by 15 to 30%", (L > 1.15) & (L <= 1.3)), ("late by more than 30%", L > 1.3), ("on time, within 5%", np.abs(L - 1) <= .05), ("early by more than 5%", L < .95)]
cuts += [("late, pauses of 3.5 to 7", ok & (grid < 7)), ("late, pauses of 7 to 10.5", ok & (grid >= 7))]
tags = np.array(sorted(set(W)))
half = {k: i % 2 for i, k in enumerate(tags)}
side = np.array([half[k] for k in W])
cuts += [("late, every other tag", ok & (side == 0)), ("late, the other tags", ok & (side == 1))]
places = np.array([str(sea.get(k, "?")) for k in W])
cuts += [(f"late, {p}", ok & (places == p)) for p in sorted(set(places))]
for word, m in cuts:
    m = m & base
    if m.sum() > 80 and len(set(W[m])) > 4:
        lo, hi = (3.5, 7) if "3.5 to 7" in word else (7, 10.5) if "7 to 10.5" in word else (3.5, 10.5)
        v, p, se = s.test(grid[m], W[m], lo, hi, 4000)
        print(f"   {word}: {m.sum()} pauses, {v:+.3f} (error {se:.3f}), p {p:.3f}")
# the smooth fall may differ between short and long lateness: beats swapped between pauses of one tag
m = ok & base
i0 = np.flatnonzero(m)
real = np.cos(2 * np.pi * grid[i0]).mean()
null = []
for _ in range(1000):
    q = grid[i0] * np.exp(rng.uniform(-.2, .2, len(i0)))
    q = q[(q >= 3.5) & (q < 10.5)]
    null.append(np.cos(2 * np.pi * q).mean())
print(f"   against the same lengths blurred by up to a fifth: {real:+.3f}, blurred {np.mean(null):+.3f} (97.5% {np.quantile(null, .975):+.3f})")
print("both beats on the same pauses, after a late click:")
for lo, hi in ((2.5, 3.5), (3.5, 5.5), (5.5, 7.5), (7.5, 10.5), (3.5, 10.5)):
    m = ok & (R >= lo) & (R < hi)
    out = []
    for r in (R, grid):
        c = np.cos(2 * np.pi * r[m])
        blur = np.mean([np.cos(2 * np.pi * r[m] * np.exp(rng.uniform(-.25, .25, m.sum()))).mean() for _ in range(300)])
        by = pd.Series(c - blur).groupby(W[m]).sum().values
        z = rng.choice([-1, 1], (10000, len(by))) @ by
        out.append(f"{c.mean() - blur:+.3f} (p {np.mean(z >= by.sum()):.3f})")
    print(f"   pauses of {lo} to {hi} gaps, {m.sum()}: from the last click {out[0]}, from the one before {out[1]}")
