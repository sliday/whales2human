"""After the third score: the two programs disagree. Why? Usage: catch_why.py S06_DIR S06_NEW_DIR clall.txt

The rolls of the first program, with the stand-in of the second (share of the usual clicks missing from 5 s before to 15 s
after), in steps, and with the limit moved.
"""
import contextlib
import importlib.util
import io
import pathlib
import re
import sys

import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location("catch", pathlib.Path(__file__).with_name("catch.py"))
c = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(c)
s, rng = c.s, np.random.default_rng(9)
rows = []
for d in sys.argv[1:3]:
    for f in sorted(pathlib.Path(d).glob("sw*prh*.mat")):
        tag = re.match(r"sw(\d\d_\d+[a-d])", f.name)[1]
        e, _ = c.overs(f)
        t = np.sort(c.clicks.sss[c.clicks.tag == "sw" + ("16_134ad" if tag == "16_134a" else tag)].values)
        if len(e) < 10 or len(t) < 1000:
            continue
        for a, b, side in e:
            if t[0] + 60 < b < t[-1] - 60:
                i = np.searchsorted(t, b)
                usual = np.median(np.diff(t[max(0, i - 60):i + 60]))
                n = np.searchsorted(t, b + 15) - np.searchsorted(t, b - 5)
                rows.append((s.WHALE.get(tag, tag), tag, 1 - min(1, n * usual / 20), side, b - a))
r = pd.DataFrame(rows, columns=["whale", "tag", "gone", "side", "time"])


def share(q, least=1):
    v = q.groupby(["whale", "tag"]).side.agg(["mean", "size"])
    v = v[v["size"] >= least]["mean"].groupby("whale").mean()
    return 50 + 50 * v.mean(), len(v)


print(f"rolls {len(r)}")
for lo, hi in ((-1, .1), (.1, .3), (.3, .5), (.5, .7), (.7, 1.01)):
    q = r[(r.gone >= lo) & (r.gone < hi)]
    m, n = share(q)
    print(f"   {100 * max(lo, 0):.0f} to {100 * min(hi, 1):.0f}% of the clicks missing: {len(q)} rolls, {50 + 50 * q.side.mean():.1f}% left over rolls, {m:.1f}% over {n} whales")
for cut in (.3, .4, .5, .6):
    for least in (1, 5):
        a, b = r[r.gone > cut], r[r.gone <= cut]
        w = []
        for k in r.whale.unique():
            x = [q[q.whale == k].groupby("tag").side.agg(["mean", "size"]) for q in (a, b)]
            x = [v[v["size"] >= least]["mean"] for v in x]
            j = x[0].index.intersection(x[1].index)
            if len(j):
                w.append(x[0][j].mean() - x[1][j].mean())
        w = np.array(w)
        z = rng.choice([-1, 1], (20000, len(w))) @ w
        print(f"   limit {100 * cut:.0f}%, at least {least} rolls on each side: {len(w)} whales, {len(a)} at a catch, difference {50 * w.mean():+.1f} points, p {np.mean(np.abs(z) >= abs(w.sum()) - 1e-12):.3f}")
