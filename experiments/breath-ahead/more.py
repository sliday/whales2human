"""After the score: is the length or the depth of the next hunt foretold under other choices? Usage: more.py clall.txt ListOfTagsUsed.txt"""
import importlib.util
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
d = s.table(sys.argv[1])
again = lambda k: k[k.groupby("tag").tag.transform("size") >= 4].reset_index(drop=True)
d["longer"] = d.groupby("tag").next.transform("median") - .7
sets = {"as scored": d, "rests up to 20 min": again(d[d.rest < np.log(20)]), "no hunt shorter than half the usual": again(d[d.next > d.longer]), "tags with 8 rests or more": d[d.groupby("tag").tag.transform("size") >= 8].reset_index(drop=True), "without the rest just before the next hunt, one earlier": None}
for w, k in sets.items():
    if k is None:
        k = d.copy()
        k["rest"] = k.groupby("tag").rest.shift(1)
        k = again(k.dropna())
    for o in ("next", "nextdeep"):
        v = s.test(k, k[o], 2000)
        print(f"{w}, {'length' if o == 'next' else 'depth, km'}: {k.tag.nunique()} tags, {len(k)} rests, slope {v[0]:+.2f} (95% {v[1]:+.2f} to {v[2]:+.2f}), one-sided p {v[3]:.4f}")
