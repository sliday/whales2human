"""Leave out calls that the sheets of two tags both credit to their own wearer. Asked for in review.

Usage: python3 -I experiments/louder/double.py S04_DIR LEVELS.csv OUT.csv [--as-others]
sw140a clip 15 overlaps sw140b clip 19, and sw140a 16 overlaps sw140b 21 (T-749). A coda marked Focal in both
with the same number of clicks and all gaps within 2 ms is one call with two owners, so one credit is wrong.
Both copies are dropped, or with --as-others kept as calls of another whale. Needs NumPy, pandas and xlrd.
"""
import pathlib
import sys

import numpy as np
import pandas as pd


def focal(folder, clip):
    t = pd.read_excel(pathlib.Path(folder) / f"{clip}.xls", sheet_name=0)
    t.columns = [str(c).strip() for c in t.columns]
    first = list(t.columns).index("ToA [sec]")
    out = []
    for k in range(len(t)):
        if t["Focal"].iloc[k] == 1:
            out.append(t.iloc[k, first:first + int(t["Coda size"].iloc[k])].astype(float).values)
    return out


r, drop = pd.read_csv(sys.argv[2]), []
for a, b in (("sw140a_Coda_15", "sw140b_Coda_19"), ("sw140a_Coda_16", "sw140b_Coda_21")):
    x, y = focal(sys.argv[1], a), focal(sys.argv[1], b)
    pairs = [(p, q) for p in x for q in y if len(p) == len(q) and np.abs(np.diff(p) - np.diff(q)).max() < .002]
    offsets = [q[0] - p[0] for p, q in pairs]
    middle = np.median(offsets)
    pairs = [(p, q) for (p, q), o in zip(pairs, offsets) if abs(o - middle) < 1]
    print(f"{a} and {b}: calls of the wearer {len(x)} and {len(y)}, credited twice {len(pairs)}, clocks {middle:.2f} s apart (spread {np.ptp([q[0] - p[0] for p, q in pairs]):.3f} s)")
    for p, q in pairs:
        for clip, t in ((a, p), (b, q)):
            hit = r.index[(r["clip"] == clip) & (r.wearer == 1) & ((r.on - t[0]).abs() < .002)]
            assert len(hit) == 1
            drop.append(hit[0])
print("copies", len(drop), "of", int(r.tag.isin(["sw140a", "sw140b"]).mul(r.wearer == 1).sum()), "calls credited to the two wearers in this table")
if "--as-others" in sys.argv:
    r.loc[drop, "wearer"] = 0
else:
    r = r.drop(index=drop)
r.to_csv(sys.argv[3], index=False)
