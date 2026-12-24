"""After the second score: does the heart speed up on the way to the surface? Exploration.

Usage: python3 -I experiments/sleeping-heart/rising.py S06_DIR clall.txt S19A.csv
Rate in pieces of 60 s of every glide that shows a beat. The same in rests, where depth hardly changes.
"""
import importlib.util
import itertools
import pathlib
import re
import sys

import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location("offwhale", pathlib.Path(__file__).with_name("offwhale.py"))
o = importlib.util.module_from_spec(spec)
spec.loader.exec_module(o)
s = o.s
d = pd.read_csv(sys.argv[2], sep=" ", usecols=["sss", "tag"], index_col=None)
n = pd.read_csv(sys.argv[3])
names = n[n.Focal == 1].groupby("Tag").Name.first()
rng, rows, rest = np.random.default_rng(5), [], []
for path in sorted(pathlib.Path(sys.argv[1]).glob("sw*prh*.mat")):
    tag = re.match(r"(sw\d\d_\d+[a-d])", path.name)[1]
    fs, A, p = s.load(sys.argv[1], tag)
    c = d.sss[d.tag == tag].values
    rise = o.final_rise(p, A, fs)
    w = int(60 * fs)
    spans = [("glide", a, b) for a, b in (o.glides(p, A, fs, c, rise[0] if rise else len(p) / fs) if len(c) else [])]
    spans += [("rest", int((a + 60) * fs), int((a + k - 60) * fs)) for a, k in o.SLEEP.get(tag, [])]
    for kind, a, b in spans:
        whole = s.envelope(s.band(A[a:b], fs), fs)
        h, t = s.beat(whole, fs)
        if h <= np.sort([s.beat(s.shuffled(whole, fs, rng), fs)[0] for _ in range(100)])[-1]:
            continue
        for i in range(a, b - w + 1, w // 2):
            hh, tt = s.beat(s.envelope(s.band(A[i:i + w], fs), fs), fs)
            if hh > .2 and .6 < (60 / tt) / (60 / t) < 1.6:  # a piece with a clear beat, not a multiple
                rows.append((kind, tag, a, np.median(p[i:i + w]), (i - a) / (b - a), 60 / tt))
r = pd.DataFrame(rows, columns=["kind", "tag", "span", "depth", "part", "rate"])
g = r[r.kind == "glide"]
print("glides: pieces", len(g), "glides", g.groupby(["tag", "span"]).ngroups, "tags", g.tag.nunique(), "names", {t: names.get(t[:2] + t[5:], "?") for t in g.tag.unique()})
for lo, hi in ((0, 100), (100, 200), (200, 300), (300, 400), (400, 600)):
    q = g[g.depth.between(lo, hi)]
    if len(q):
        print(f"   {lo} to {hi} m: {q.groupby('tag').rate.median().mean():.1f} a minute (mean of tags), pieces {len(q)}, tags {q.tag.nunique()}, lowest {q.rate.min():.1f}")


def slope(q, x):
    """Change of ln rate with x inside each span, pooled."""
    y = np.log(q.rate) - np.log(q.rate).groupby([q.tag, q.span]).transform("mean")
    z = q[x] - q[x].groupby([q.tag, q.span]).transform("mean")
    return y, z


y, z = slope(g, "depth")
b = (y * z).sum() / (z ** 2).sum()
per = {k: (y[i] * z[i]).sum() for k, i in g.groupby("tag").groups.items()}
v = np.array(list(per.values()))
flips = np.array(list(itertools.product([1, -1], repeat=len(v)))) @ v
print(f"inside a glide: rate per 100 m deeper {100 * (np.exp(100 * b) - 1):+.1f}%, slower with depth in {sum(x < 0 for x in v)} of {len(v)} tags, sign flips over tags p {np.mean(np.abs(flips) >= abs(v.sum()) - 1e-9):.3f}")
q = r[r.kind == "rest"]
y, z = slope(q, "part")
print(f"inside a rest, from start to end: {100 * (np.exp((y * z).sum() / (z ** 2).sum()) - 1):+.1f}%, pieces {len(q)}")
one = g.groupby(["tag", "span"]).apply(lambda q: pd.Series(dict(deep=q.sort_values("depth").rate.tail(max(1, len(q) // 3)).median(), high=q.sort_values("depth").rate.head(max(1, len(q) // 3)).median(), n=len(q))))
one = one[one.n >= 4]
print(f"top third of a glide against bottom third: {one.high.mean():.1f} and {one.deep.mean():.1f} a minute, faster near the surface in {(one.high > one.deep).sum()} of {len(one)} glides")
