"""The old days of plan-new-tags.md once more, with the tag that `new_tags.py --ours` leaves out. Written on 24 December 2026, before any new data. The rules of new_tags.py are used unchanged.

  both_tags.py INPUTS         INPUTS holds retagged.csv and S06/ as in README.md. Prints totals by day
"""
import sys
from pathlib import Path

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
from new_tags import KIND, STILL, days, show
from score import HELD, OPEN, read

folder = Path(sys.argv[1])
codas, _, on = read(folder)
name, C, D = {**OPEN, **HELD}, [], {}
for tag in codas:
    m = loadmat(next((folder / "S06").glob(f"sw??_{tag[2:]}prh*.mat")), variable_names=["p", "fs"])
    p, fs = m["p"].ravel(), float(m["fs"].ravel()[0])
    s = np.arange(int(len(p) / fs))
    D[tag] = s[on[tag][0]:on[tag][1]], p[(s * fs).astype(int)][on[tag][0]:on[tag][1]]
    C += [(name[tag[2:5]], tag, c[0], c[1]) for c in codas[tag] if c[3] == KIND]
print("The data the prediction came from, not a test")
for text, use in (("AS PUBLISHED, without sw16_133b", [c for c in C if c[1] != "sw133b"]), ("BY THE RULE, all tags", C)):
    print(text)
    show(days(use, D))
    show(days(use, D, STILL), ("at the surface", "hanging"))
# after review: deployments.csv ends sw16_133b at 16,260 s, but it floats evenly only from 55 s later.
m = loadmat(next((folder / "S06").glob("sw16_133bprh*.mat")), variable_names=["p", "fs"])
p, fs, (a, b) = m["p"].ravel(), float(m["fs"].ravel()[0]), on["sw133b"]
s = np.arange(a, b + 50)
D["sw133b"] = s, p[(s * fs).astype(int)]
print("THE SAME, sw16_133b 50 s longer, until shortly before it floats evenly")
show(days(C, D))
