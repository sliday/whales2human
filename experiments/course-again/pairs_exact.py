"""Planned score by pair, every alignment of the two records counted once. pairs_exact.py S06   (after the score, no plan)

course_again.py draws 1,999 times with repeats from fewer than 100 alignments, which makes p too small for one pair."""
import sys

import numpy as np

import course_again as c

N = c.news(c.load(sys.argv[1], c.TEN), c.WINDOW)
for q in c.h.mates(N):
    name, d, a, b, n = c.h.tables(N, [q], c.WINDOW)[0]
    r = d / np.sqrt(a * b)
    k = (r[1:] >= r[0]).sum()
    print(f"{name}: agreement {r[0]:+.3f}, {k} of {len(r) - 1} other alignments as large, p {(1 + k) / len(r):.3f}, {n} moments")
