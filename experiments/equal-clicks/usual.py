"""After the score: usual clicks alone. Usage: usual.py clall.txt ListOfTagsUsed.txt sizefromIPIs.xlsx

Some lists hold the fast clicks of a chase, others do not. So the number of all clicks cannot be compared between tags.
Here a click counts if the gap after it is 0.25 to 4 s. Also: the share of fast clicks and of pauses by tag.
"""
import importlib.util
import pathlib
import sys

import numpy as np
import pandas as pd

here = pathlib.Path(__file__).with_name("score.py")
spec = importlib.util.spec_from_file_location("score", here)
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
src = here.read_text()
old = "v.append((np.log(t[b - 1] - t[a]), np.log(b - a),"
assert old in src
g = {"__name__": "usual"}
exec(compile(src.replace(old, "v.append((np.log(t[b - 1] - t[a]), np.log(((h > .25) & (h < 4)).sum()),"), "usual", "exec"), g)
d, all_clicks = g["table"](), s.table()
# share of fast clicks hunt by hunt, the median for each tag. The first version took the difference of two medians, which overstates single tags
raw = {}
for tag, q in pd.read_csv(sys.argv[1], sep=" ").dropna().groupby("tag"):
    if tag in set(d.tag):
        q = q.sort_values("sss")
        t, z = q.sss.values, q.z.values
        g = np.diff(t)
        cut = np.r_[0, np.flatnonzero(g > 300) + 1, len(t)]
        raw[tag] = np.median([np.mean(g[a:b - 1] <= .25) for a, b in list(zip(cut, cut[1:]))[1:-1] if b - a >= 600 and z[a:b].max() >= 200])
d["fast"] = d.tag.map(raw)
d["male"] = d.place.isin(["Norway", "Delaware", "Kaikoura"])
d["share"] = np.exp(d.number + d.gap - d.time)  # usual clicks times their gap, as a share of the hunt
print("clicks with a gap of 0.25 s or less, share of all listed, hunt by hunt, median and range of tags by place: " + ", ".join(f"{p} {100 * q.fast.median():.0f}% ({100 * q.fast.min():.0f} to {100 * q.fast.max():.0f})" for p, q in d.groupby("place")))
sets = [("all tags", d), ("tags with under 10% of fast clicks", d[d.fast < .1].reset_index(drop=True)), ("without Norway", d[d.place != "Norway"].reset_index(drop=True)), ("without Norway and Kaikoura", d[~d.place.isin(["Norway", "Kaikoura"])].reset_index(drop=True))]
for word, q in sets:
    for how, w in (("", ""), ("place", ", place taken out"), ("depth", ", depth taken out")):
        if how and word != "all tags":
            continue
        m, lo, hi = s.ci(q, q[list(s.NAMES)].values, how)
        print(f"usual clicks, {word}{w}, {len(q)} tags: " + "; ".join(f"{k} {a:+.2f} ({b:+.2f} to {c:+.2f})" for k, a, b, c in zip(s.NAMES, m, lo, hi)) + (f" -> {s.verdict(lo, hi)}" if not how else ""))
for p, q in d.groupby("place"):
    print(f"   {p}: {len(q)} tags, {np.exp(q['size'].median()):.1f} m, gap {np.exp(q.gap.median()):.2f} s, hunt {np.exp(q.time.median()) / 60:.0f} min, {np.exp(q.number.median()):.0f} usual clicks, filling {100 * q.share.median():.0f}% of the hunt")
one = lambda q, C: np.linalg.lstsq(np.column_stack([q["size"], np.ones(len(q)), *C]), q[["gap", "time", "number"]].values, rcond=None)[0][0]
print("places with males alone (Norway, Delaware, Kaikoura) taken out as a group: " + ", ".join(f"{k} {v:+.2f}" for k, v in zip(("gap", "time", "usual clicks"), one(d, [d.male.astype(float)]))))
