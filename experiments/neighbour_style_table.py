"""Repeat the main test of neighbour-style-plan.md from the small table, without the figure. Added after review.

  python -I neighbour_style_table.py neighbour_style_points.csv
"""
import csv
import statistics as st
import sys
from itertools import permutations

rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8", newline="")))
clans = sorted({r["first_clan"] for r in rows})
pairs = [(r["first_clan"], r["second_clan"]) for r in rows]
overlap = [float(r["overlap"]) for r in rows]
for column in ("distance_other_codas", "distance_identity_codas"):
    d = {p: float(r[column]) for p, r in zip(pairs, rows)}
    r = []
    for order in permutations(clans):
        to = dict(zip(clans, order))
        r.append(st.correlation(overlap, [d[to[a], to[b]] for a, b in pairs]))
    print("%s: %d points, r %.3f, %d relabellings, one-sided p %.3f, two-sided p %.3f" % (
        column, len(d), r[0], len(r), st.fmean(x <= r[0] + 1e-12 for x in r), st.fmean(abs(x) >= abs(r[0]) - 1e-12 for x in r)))
