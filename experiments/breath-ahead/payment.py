"""After the score: does a whale rest longer after a longer hunt? Usage: payment.py clall.txt"""
import importlib.util
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
rng = np.random.default_rng(5)


def slopes(d, short=None):
    """log rest on log last hunt within tags, with the last hunt's depth, both ways through the water and the place in the record taken out"""
    w = lambda v: v - v.groupby(d.tag).transform("mean")
    C = np.column_stack([w(d[c]) for c in ("deep", "up", "down", "n")])
    out = lambda v: v - C @ np.linalg.lstsq(C, v, rcond=None)[0]
    x, y = out(w(d["last"]).values), out(w(d.rest).values)
    dates = list(d.groupby("date").indices.values())
    boot = []
    for _ in range(3000):
        k = np.concatenate([dates[i] for i in rng.integers(len(dates), size=len(dates))])
        boot.append(x[k] @ y[k] / (x[k] @ x[k]))
    tags = list(d.groupby("tag").indices.values())
    b, null = x @ y / (x @ x), []
    for _ in range(3000):
        o = np.arange(len(d))
        for k in tags:
            o[k] = rng.permutation(k)
        null.append(x[o] @ y / (x @ x))
    return b, *np.quantile(boot, [.025, .975]), np.mean(np.abs(null) >= abs(b))


d = s.table(sys.argv[1])
usual = d.groupby("tag")["last"].transform("median")
for word, k in (("all", d), ("last hunt at least half the usual length", d[d["last"] > usual - .7]), ("rests up to 20 min", d[d.rest < np.log(20)])):
    k = k[k.groupby("tag").tag.transform("size") >= 4].reset_index(drop=True)
    b, lo, hi, p = slopes(k)
    print(f"{word}: {k.tag.nunique()} tags, {len(k)} rests; a hunt twice as long is followed by a rest {100 * (2 ** b - 1):+.0f}% longer (95% {100 * (2 ** lo - 1):+.0f} to {100 * (2 ** hi - 1):+.0f}), two-sided p {p:.3f}; spread of the last hunt within a tag {100 * (np.exp((k['last'] - k.groupby('tag')['last'].transform('mean')).std()) - 1):.0f}%, of the rest {100 * (np.exp((k.rest - k.groupby('tag').rest.transform('mean')).std()) - 1):.0f}%")
