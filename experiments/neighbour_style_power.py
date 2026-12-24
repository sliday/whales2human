"""How often would the clan test of neighbour_style.py find a link as large as the published one? Added after review.

  python -I neighbour_style_power.py neighbour_style_points.csv

Relabel the clans of the 42 real distances, so that no link is left, and add the published slope times a factor.
All 5,040 relabellings are used once, so nothing is random.
"""
import csv
import itertools
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import neighbour_style as ns  # noqa: E402

over, dist = np.eye(7), np.zeros((7, 7))
for r in csv.DictReader(open(sys.argv[1], encoding="utf-8")):
    i, j = ns.CLANS.index(r["first_clan"]), ns.CLANS.index(r["second_clan"])
    over[i, j], dist[i, j] = float(r["overlap"]), float(r["distance_other_codas"])
x = over[ns.OFF] - over[ns.OFF].mean()
slope = x @ dist[ns.OFF] / (x @ x)
print("published slope %.2f" % slope)
for k in (0, 1, 2.5, 2.7, 3):
    hit = np.zeros(2)
    for p in itertools.permutations(range(7)):
        p = list(p)
        one, two = ns.ranks(ns.relabel(over, dist[np.ix_(p, p)] + k * slope * over))
        hit += two <= .05, one <= .05
    print("true slope %.1f times the published one: found in %.0f%% of 5,040 worlds two-sided, %.0f%% one-sided" % (k, *hit / 50.4))
