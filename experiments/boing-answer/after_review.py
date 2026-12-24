"""Added AFTER THE REVIEW. Two checks of things the reviewer found, with the study's own functions.

1. How often does the planned verdict change when only the random draws of days change?
2. The later result with the whole 300 s either side as the usual level, instead of 2 to 5 minutes away.
usage: python3 -I after_review.py BOINGS_CSV      (needs boing.py and after.py beside it, numpy)
"""
import os, sys
from collections import Counter
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import boing as b
import after

tr = b.load(sys.argv[1])
pr = b.pairs(tr)
near, far, unh = b.tally(tr, pr, b.NEAR), b.tally(tr, pr, b.FAR), b.tally(tr, pr, b.NEAR, unheard=True)
v = [b.verdict(near, far, unh, np.random.default_rng(k)) for k in range(1, 201)]
low = [q[1][1] for q in v]
print("1. planned verdict with random seeds 1 to 200:", dict(Counter(q[0] for q in v)))
print(f"   lower end of the near range {min(low):.4f} to {max(low):.4f}, middle {np.median(low):.4f}")
print("2. slow with slow, calls 10 to 30 s after arrival, observed / due")
rng = np.random.default_rng(3)
for name, base in (("usual level from 2 to 5 minutes away", (120, 300)), ("usual level from all 5 minutes either side", (0, 300))):
    after.BASE = base
    q = after.rows(tr, pr)
    q = q[q[:, 4] == 0]
    print(name)
    for lo, hi in ((5, 10), (10, 20), (20, 30), (30, 45), (45, 60), (60, 90), (10, 45)):
        print(f"   {lo}-{hi} km: {after.r3(q[(q[:, 3] >= lo) & (q[:, 3] < hi)], rng)}")
