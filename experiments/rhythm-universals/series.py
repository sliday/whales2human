"""Do hunting clicks slow down before a pause? See plan-2.md.

Usage: python3 -I experiments/rhythm-universals/series.py clall.txt ListOfTagsUsed.txt --count | --real
Needs NumPy and pandas.
"""
import hashlib
import sys

import numpy as np
import pandas as pd

WANT = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
with open(sys.argv[1], "rb") as f:
    if hashlib.file_digest(f, "sha256").hexdigest() != WANT:
        sys.exit("unexpected version of the click list")
d = pd.read_csv(sys.argv[1], sep=" ", usecols=["sss", "tag"], index_col=None)
place = pd.read_csv(sys.argv[2], sep=r"\s+").set_index("tag").location
rows = []
for tag, t in d.groupby("tag").sss:
    t = np.sort(t.values)
    g = np.diff(t)
    ok = (g >= .2) & (g <= 2.5)
    for end in np.flatnonzero(g >= 3):  # the pause; the series is the unbroken run of usual gaps before it
        bad = np.flatnonzero(~ok[:end])
        start = bad[-1] + 1 if len(bad) else 0
        s = g[start:end]
        if len(s) >= 19:
            rows.append((tag, len(s) + 1, s[-1] / np.median(s[-6:-1]), s[-12] / np.median(s[-17:-12]), s[0] / np.median(s[1:6]), np.median(s)))
r = pd.DataFrame(rows, columns=["tag", "clicks", "last", "middle", "first", "gap"])
r["sea"] = r.tag.map(place).fillna("not listed")
r = r[r.groupby("tag").tag.transform("size") >= 10]
print(f"tags {r.tag.nunique()}, series {len(r)}, by sea:", r.groupby("sea").tag.nunique().to_dict(), "| clicks in a series, quartiles", r.clicks.quantile([.25, .5, .75]).tolist())
if "--count" in sys.argv:
    sys.exit()
rng = np.random.default_rng(1)
for k in ("last", "middle", "first"):
    r[k] = np.where(r[k].between(.6, 1.67), np.log(r[k]), np.nan)
print("ratios left out:", {k: f"{100 * r[k].isna().mean():.1f}%" for k in ("last", "middle", "first")})
t = r.groupby("tag").agg(sea=("sea", "first"), last=("last", "mean"), middle=("middle", "mean"), first=("first", "mean"))
t["block"] = t.sea + t.index.str[:4]


def show(name, x, block):
    b, v = pd.factorize(block)[0], x.values
    draws = []
    for _ in range(4000):
        w = np.bincount(rng.integers(b.max() + 1, size=b.max() + 1), minlength=b.max() + 1)[b]
        draws.append((w * v).sum() / max(w.sum(), 1))
    lo, hi = np.quantile(draws, [.025, .975])
    print(f"{name:44} {100 * (np.exp(v.mean()) - 1):+.1f}% ({100 * (np.exp(lo) - 1):+.1f} to {100 * (np.exp(hi) - 1):+.1f}), {len(v)} tags")


show("last gap, end minus middle", t["last"] - t.middle, t.index)
show("   tags of a place and year together", t["last"] - t.middle, t.block)
show("   last gap alone", t["last"], t.index)
show("   middle alone", t.middle, t.index)
show("first gap minus middle", t["first"] - t.middle, t.index)
for sea, q in t.groupby("sea"):
    if len(q) >= 4:
        show(f"   {sea}", q["last"] - q.middle, q.index)
for lo, hi in ((20, 60), (61, 200), (201, 1e9)):
    q = r[r.clicks.between(lo, hi)].groupby("tag")[["last", "middle"]].mean().dropna()
    show(f"   series of {lo} to {hi:.0f} clicks" if hi < 1e9 else f"   series over {lo - 1} clicks", q["last"] - q.middle, q.index)
