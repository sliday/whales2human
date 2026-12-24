"""After review: how the slope hangs on the shortest and longest gap let in. Usage: floor.py clall.txt"""
import importlib.util
import pathlib
import sys

import numpy as np
import pandas as pd

sys.argv.append("--none")
spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
gaps = [np.diff(np.sort(q.sss.values)) for _, q in pd.read_csv(sys.argv[1], sep=" ").groupby("tag")]
gaps = [g for g in gaps if len(g) >= 200]


def errors(g, lo, hi):
    w = np.lib.stride_tricks.sliding_window_view(g, 13)
    ok = ((w >= lo) & (w <= hi)).all(1)
    m = np.median(np.delete(w, (5, 6, 7), 1), 1)
    return m, w[:, 6] - (w[:, 5] + w[:, 7]) / 2, ok


for lo, hi in ((0, 1e9), (0, 4), (.05, 4), (.1, 4), (.1, 1e9), (.15, 4), (.2, 4), (.25, 4)):
    b, cut, n = [], 0, 0
    for g in gaps:
        m, e, ok = errors(g, lo, hi)
        k = (m >= s.EDGES[0]) & (m < s.EDGES[-1])
        cut, n = cut + (k & ~ok).sum(), n + k.sum()
        b.append(s.beta(m[ok], e[ok])[0])
    v, a, c, t = s.mean(np.array(b))
    print(f"gaps from {lo} to {hi if hi < 100 else 'any'} s: slope {v:.2f} (95% {a:.2f} to {c:.2f}), {t} tags, {100 * cut / n:.0f}% of the places in the scored range left out")
