"""After review: how the slope hangs on the silence that ends a hunt. Usage: cutoff.py clall.txt"""
import importlib.util
import pathlib
import re
import sys

import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
clicks = {t: q.sort_values("sss")[["sss", "z"]].values for t, q in pd.read_csv(sys.argv[1], sep=" ").groupby("tag")}
for end, low in ((4, 8), (5, 8), (6, 8), (7, 8), (8, 8), (9, 9), (10, 10)):
    rows = []
    for tag, c in clicks.items():
        t, z = c.T
        k = np.flatnonzero(np.diff(t) > 60 * end)
        h = [(t[i], t[j], np.nanmax(z[i:j + 1]), np.nanmedian(z[max(i, j - 4):j + 1]), np.nanmedian(z[i:i + 5])) for i, j in zip(np.r_[0, k + 1], np.r_[k, len(t) - 1]) if j - i > 300]
        rows += [(tag, n, np.log((b[0] - a[1]) / 60), np.log((b[1] - b[0]) / 60), np.log((a[1] - a[0]) / 60), a[2] / 1000, a[3] / 1000, b[4] / 1000, b[2] / 1000) for n, (a, b) in enumerate(zip(h, h[1:])) if n + 1 < len(h) - 1 and 60 * low < b[0] - a[1] < 1800]
    d = pd.DataFrame(rows, columns=["tag", "n", "rest", "next", "last", "deep", "up", "down", "nextdeep"])
    d = d[d.groupby("tag").tag.transform("size") >= 4].dropna().reset_index(drop=True)
    d["date"] = [re.sub(r"[a-z]+$", "", t) for t in d.tag]
    v = s.test(d, d.next, 2000)
    print(f"a hunt ends after {end} min of silence, rests of {low} to 30 min: {d.tag.nunique()} tags, {len(d)} rests, slope {v[0]:+.2f} (95% {v[1]:+.2f} to {v[2]:+.2f}), one-sided p {v[3]:.4f}", flush=True)
