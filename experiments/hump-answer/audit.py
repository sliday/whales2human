"""After the vote: is an "answer" made by another whale at all? The arrival times at two tags tell.

Usage: python3 -I audit.py DIR LAGS      (NumPy, pandas)   LAGS: folder with <tag A>_<tag B>.csv from peaks.py
The times in the names of the files are rounded to .1 s, so lags are read within 100 ms. If the caller changes from the wearer of A to the wearer
of B, the lag changes by 2.7 ms for whales 2 m apart, but only if the sound starts at the tag. Made 4 m ahead of it, by 0.6 ms (recount.py, 6).
The same source keeps its lag. A kept lag does not show one source.
"""
import importlib.util
import pathlib
import sys

import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location("s", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
fold = lambda v: np.abs((v + 50) % 100 - 50)
SAME, GOOD = 1.5, .8  # ms, largest height of the second peak of the correlation against the first
d, total = s.table(sys.argv[1]), {}
for g, x in d.groupby("group"):
    c, tags = s.calls(x)
    first = x[x.tag == tags[0]].t.to_numpy()
    off = {k: 0 if k == tags[0] else s.offset(first, x[x.tag == k].t.to_numpy())[0] for k in tags}
    lag = {}
    for i, a in enumerate(tags):
        for b in tags[i + 1:]:
            f = pathlib.Path(sys.argv[2]) / f"{a}_{b}.csv"
            if f.exists():
                y = pd.read_csv(f)
                y = y[y.h2 < GOOD]
                lag[a, b] = lag[b, a] = (y.t_a.to_numpy() - off[a], y.lag1.to_numpy())
    if not lag:
        continue

    def change(t, u, a, b):  # change of lag between the calls at t and u on tags a and b, nan if one is not measured well
        if (a, b) not in lag:
            return np.nan
        at, l = lag[a, b]
        i, j = np.argmin(np.abs(at - t)), np.argmin(np.abs(at - u))
        return fold(l[i] - l[j]) if abs(at[i] - t) < .45 and abs(at[j] - u) < .45 and i != j else np.nan

    tr, res = s.trains(c, tags, True), {"answers": [], "same caller": [], "caller changes": [], "a minute apart": []}
    for k, (st, _, _) in tr.items():
        other = c[c.who.isin([u for u in tr if u != k])]
        for t in st:
            q = other[(other.end <= t) & (other.end >= t - s.ANSWER)]
            if len(q):
                res["answers"].append(change(q.t.iloc[-1], t, q.who.iloc[-1], k))
    for (a, w, e), (b, v) in zip(c[["t", "who", "end"]].to_numpy()[:-1], c[["t", "who"]].to_numpy()[1:]):
        if w in tr and v in tr and b - e < s.ANSWER:
            if w == v:
                res["same caller"] += [change(a, b, w, u) for u in tags if u != w]
            else:
                res["caller changes"].append(change(a, b, w, v))
    for q in {tuple(sorted(k)) for k in lag}:
        at, l = lag[q]
        j = np.searchsorted(at, at + 60)
        res["a minute apart"] += list(fold(l[j[j < len(at)]] - l[:np.sum(j < len(at))]))
    out = []
    for word, v in res.items():
        v = np.array(v, float)
        v = v[np.isfinite(v)]
        total.setdefault(word, []).append(v)
        if len(v):
            out.append(f"{word}: {np.sum(v < SAME)} of {len(v)} keep the lag within {SAME} ms, median change {np.median(v):.1f} ms")
    print(f"{g}: " + " | ".join(out), flush=True)
for word in total:
    v = np.concatenate(total[word])
    print(f"ALL, {word}: {np.sum(v < SAME)} of {len(v)} keep the lag ({100 * np.mean(v < SAME):.0f}%)")
