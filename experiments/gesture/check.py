"""Second program, no shared code: pitch and roll of the file, triples of calls A B A against A A A in the same bout. Usage: check.py S19A.csv S06_DIR S06_NEW_DIR

In three calls in a row the middle one is of another type or not. Its posture is set against the mean of its two neighbours. If a type has a
posture of its own the odd one out stands off more. Chance: signs of the bouts.
"""
import os
import sys

import numpy as np
import pandas as pd
import scipy.io

rng = np.random.default_rng(6)
d = pd.read_csv(sys.argv[1], usecols=[0, 1, 2, 3, 4], names=["tag", "t", "d", "k", "own"], header=0, index_col=False)
d = d[(d.own == 1) & ~((d.tag == "sw106a") & (d.t > 30625))].sort_values(["tag", "t"])
files = {f[2:4] + f[5:8].lstrip("0") + f[8]: os.path.join(p, f) for p in sys.argv[2:4] for f in os.listdir(p) if f.endswith(".mat")}
key = {k[2:]: v for k, v in files.items()}
out = []
for tag, q in d.groupby("tag"):
    name = tag[2:].lstrip("0")
    if name in ("106b", "114b", "119b") or name not in key:
        continue
    m = scipy.io.loadmat(key[name], variable_names=["pitch", "roll", "fs"])
    fs = float(np.squeeze(m["fs"]))
    p, r = (np.nan_to_num(np.ravel(m[x])) for x in ("pitch", "roll"))
    u = np.stack([np.sin(p), np.cos(p) * np.sin(r), np.cos(p) * np.cos(r)], 1)
    at = lambda t: (lambda v: v / np.linalg.norm(v))(u[max(0, int((t - .5) * fs)):int((t + .5) * fs) + 1].mean(0))
    t, w, k = q.t.values, (q.t + q.d / 2).values, q.k.values
    bout = np.cumsum(np.r_[0, np.diff(t) > 120])
    for i in range(1, len(t) - 1):
        if bout[i - 1] == bout[i + 1] and k[i - 1] == k[i + 1] and w[i + 1] < len(p) / fs - 1:
            a, b, c = at(w[i - 1]), at(w[i]), at(w[i + 1])
            n = a + c
            out.append((tag, tag + str(bout[i]), k[i] != k[i - 1], np.degrees(np.arccos(np.clip(b @ n / np.linalg.norm(n), -1, 1))), t[i + 1] - t[i - 1]))
o = pd.DataFrame(out, columns=["tag", "bout", "odd", "off", "span"])
o["y"] = np.log(o.off + 1)
o["g"] = np.log(o.span)
c = np.polyfit(o.g - o.groupby("bout").g.transform("mean"), o.y - o.groupby("bout").y.transform("mean"), 1)[0]
o["y"] -= c * o.g
both = o.groupby(["bout", "odd"]).y.agg(["mean", "size"]).unstack()
both = both.dropna()
x = (both["mean"][True] - both["mean"][False]).values
w = 1 / (1 / both["size"][True] + 1 / both["size"][False]).values
z = np.array([np.average(x * rng.choice([-1, 1], len(x)), weights=w) for _ in range(20000)])
print(f"{len(o)} triples, {int(o.odd.sum())} with an odd one in the middle; {len(both)} bouts with both kinds; median off by {o.off[o.odd].median():.1f} and {o.off[~o.odd].median():.1f} degrees; odd one off by {100 * (np.exp(np.average(x, weights=w)) - 1):+.0f}%, one-sided p {np.mean(z >= np.average(x, weights=w)):.4f}")
