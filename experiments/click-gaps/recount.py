"""The counts of click_gaps.py once more, from the depth to the clicks and without its code. recount.py CLALL.TXT S06"""
import glob
import sys

import numpy as np
import pandas as pd
from scipy.io import loadmat

d = pd.read_csv(sys.argv[1], sep=r"\s+", header=0, names=["row", "s", "tag", "z"], quotechar='"')
total = dict(long=0, long_up=0, short=0, short_up=0, rest=0, rest_gap=0)
for f in sorted(glob.glob(sys.argv[2] + "/*prh*.mat")):
    tag = f.rsplit("/", 1)[1][:9]
    c = d[(d.tag == tag) & d.z.notna()].sort_values("s")
    if tag in ("sw16_115b", "sw16_134a") or c.empty:                               # another scale of depth, and another whale's clicks, see README.md
        continue
    m = loadmat(f)
    fs, p = m["fs"].item(), m["p"].ravel()
    k = np.searchsorted(c.s.values * fs, np.arange(len(p)), "right")               # how many clicks came before each sample
    inside = (k > 0) & (k < len(c))
    g = pd.DataFrame({"k": k[inside], "p": p[inside]}).groupby("k").p.min()        # shallowest depth between two clicks
    wait = pd.Series(np.diff(c.s.values), index=np.arange(1, len(c))).reindex(g.index)
    for name, x in (("long", wait >= 480), ("short", (wait > 120) & (wait < 480))):
        total[name] += int(x.sum())
        total[name + "_up"] += int((g[x] < 5).sum())
    # a rest: from the last sample at 20 m before a stay above it to the first one after it, deep dives on both sides
    state = np.where(p > 250, 2, np.where(p < 20, 0, 1))
    turn, last, top = [], None, None
    for i in np.flatnonzero(np.diff(state, prepend=-1)):
        if state[i] == 0 and last == 2:
            top = i
        if state[i] == 2:
            if last == 0 and top is not None:
                turn.append((top, i))
            last = 2
        elif state[i] == 0:
            last = 0
    for a, b in turn:
        if inside[a] and inside[b]:
            total["rest"] += 1
            total["rest_gap"] += int((wait.reindex(np.unique(k[a:b])) >= 480).any())
print(total)
