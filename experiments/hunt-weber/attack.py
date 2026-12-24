"""After the score: usage attack.py clall.txt ListOfTagsUsed.txt

1. Laws with a fixed error beside: spread^2 = a^2 + (w gap)^2 (Weber), a^2 + c gap (counter), a^2 alone, by tag.
2. Gaps above 0.5 s only, where a fixed error of marks weighs little. 3. Is it a timer: are errors free of each other?
4. Steady stretches only, chosen by the gaps around and not by the gap itself.
"""
import importlib.util
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
data = [d for d in s.load() if len(d[2])]
win = {"weber": 0, "counter": 0, "fixed": 0}
A, W, n = [], [], 0
for _, sea, m, e in data:
    x, y, _ = s.curve(m, e)
    if len(x) < 5 or np.ptp(x) < np.log(1.8):
        continue
    n += 1
    g, best = np.exp(x), {}
    for name, f in (("weber", g ** 2), ("counter", g), ("fixed", 0 * g)):
        err = []
        for a in np.r_[0, np.geomspace(.0005, .05, 60)]:
            for w in (np.geomspace(.001, .3, 120) if name != "fixed" else [0]):
                p = np.log(np.maximum(a ** 2 + w ** 2 * f, 1e-12)) / 2
                err.append((((y - p) ** 2).sum(), a, w))
        best[name] = min(err)
    win[min(best, key=lambda k: best[k][0])] += 1
    A.append(best["weber"][1]), W.append(best["weber"][2])
print(f"best law by tag, {n} tags: {win}; Weber fit: fixed error {1000 * np.median(A):.1f} ms, {100 * np.median(W):.1f}% of the gap in the median tag (quartiles {100 * np.quantile(W, .25):.1f} to {100 * np.quantile(W, .75):.1f})")
r = []
for _, _, m, e in data:
    k = m > .5
    r.append(s.beta(m[k], e[k])[0] if k.sum() > 500 else np.nan)
v, lo, hi, c = s.mean(np.array(r))
print(f"beta for gaps above 0.5 s: {v:.2f} (95% {lo:.2f} to {hi:.2f}), {c} tags")
import pandas as pd
rho, calm = [], []
for _, q in pd.read_csv(sys.argv[1], sep=" ").groupby("tag"):
    g = np.diff(np.sort(q.sss.values))
    if len(g) < 2000:
        continue
    w = np.lib.stride_tricks.sliding_window_view(g, 13)
    w = w[((w >= .1) & (w <= 4)).all(1)]
    med = np.median(np.delete(w, (5, 6, 7), 1), 1)
    z = np.clip(np.log(w[:, 5:8] / med[:, None]), -.3, .3)
    rho.append(np.corrcoef(z[:, 0], z[:, 1])[0, 1])
    side = np.delete(w, (5, 6, 7), 1)
    even = np.ptp(np.log(side), axis=1)
    k = even < np.quantile(even, .3)
    calm.append(s.beta(med[k], (w[:, 6] - (w[:, 5] + w[:, 7]) / 2)[k])[0])
print(f"neighbouring gaps against the usual one: correlation {np.median(rho):+.2f} in the median tag (0: free errors of a timer, above 0: the tempo itself moves)")
v, lo, hi, c = s.mean(np.array(calm))
print(f"beta in the steadiest 30% of places, judged by the gaps around: {v:.2f} (95% {lo:.2f} to {hi:.2f}), {c} tags")
