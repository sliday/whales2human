"""After the vote, exploratory: only callers who are 6 dB or more louder on their own tag than on every other one.

Usage: python3 -I experiments/hump-answer/loud.py DIR LAGS      (NumPy, pandas)   LAGS: folder with <tag A>_<tag B>.csv from peaks.py
A call with a marked caller below that margin, or without a measured margin, counts as a call of nobody known. A run may begin only if no such call
ended in the 8 s before it, because that call could belong to the same whale. The moved starts of the chance level pass the same rule.
Corrected on 2026-12-24 after review: the first version asked this of the real starts only, which made chance too high (4 of 227 against 4.2).
"""
import importlib.util
import pathlib
import sys

import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location("s", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
d, need = s.table(sys.argv[1]), 6.
margin = {}
for f in pathlib.Path(sys.argv[2]).glob("*.csv"):
    a, b = f.stem[:9], f.stem[10:]
    for ta, tb, l in pd.read_csv(f)[["t_a", "t_b", "louder_a"]].to_numpy():
        for k, t, v in ((a, ta, l), (b, tb, -l)):
            key = k, round(t, 1)
            margin[key] = min(margin.get(key, 99), v)
low = np.array([w in ("focal", "pfocal") and margin.get((a, round(t, 1)), -99) < need for a, t, w in zip(d.tag, d.t, d.who)])
d.loc[low, "who"] = "unknown"
N, total = 4000, []
for g, x in d.groupby("group"):
    c, tags = s.calls(x)
    unclear = np.sort(c.end.to_numpy()[(c.who == "?").to_numpy()])
    clear = lambda v: v[np.searchsorted(unclear, v, side="right") == np.searchsorted(unclear, v - s.QUIET, side="right")]
    tr, row = s.trains(c, tags, True), np.zeros((6, N))
    for k, (st, _, _) in tr.items():
        ends = np.sort(np.concatenate([v[2] for u, v in tr.items() if u != k] or [np.array([])]))
        if not len(ends):
            continue
        kept = clear(st)
        row[0] += s.answers(kept, ends)
        row[1] += len(kept)
        for i, h in enumerate(s.rng.choice([-1, 1], N) * s.rng.uniform(20, 120, N)):
            v = clear(st + h)
            row[2, i] += s.answers(v, ends)
            row[3, i] += len(v)
            v = clear(kept + h)
            row[4, i] += s.answers(v, ends)
            row[5, i] += len(v)
    total.append((g, row))
real, runs, null, left, null2, left2 = sum(r for _, r in total)
print(f"callers louder by {need:.0f} dB or more: {real[0]:.0f} of {runs[0]:.0f} runs begin as answers, by chance {null.mean():.1f} ({np.quantile(null, .025):.0f} to {np.quantile(null, .975):.0f}) of {left.mean():.0f} moved starts that pass the rule, "
      f"two-sided p {(1 + np.sum(np.abs(null - null.mean()) >= abs(real[0] - null.mean()))) / (N + 1):.4f}")
print(f"  as a share: {real[0] / runs[0]:.1%} against {null.sum() / left.sum():.1%}")
print(f"  if only the {runs[0]:.0f} runs themselves are moved: {null2.mean():.1f} by chance, {left2.mean():.0f} of them pass the rule after the move, {null2.sum() / left2.sum():.1%}")
print("  by group: " + ", ".join(f"{g} {r[0, 0]:.0f} of {r[1, 0]:.0f} against {r[2].mean():.1f} of {r[3].mean():.0f}" for g, r in total))
