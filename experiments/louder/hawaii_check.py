"""Second calculation for the third plan, no shared code. Usage: hawaii_check.py experiments/hawaii-codas.csv

Each coda just after (or just before) another whale against the nearest coda alone from the same
direction within 60 s: louder or fainter. Signs of one minute are flipped together.
"""
import csv
import random
import sys
from collections import defaultdict

random.seed(9)
seas = defaultdict(list)
for r in csv.DictReader(open(sys.argv[1], newline="")):
    if float(r["likely"]) >= .5 and "endfire" not in r["flags"] and "double" not in r["flags"]:
        seas[r["encounter"]].append((float(r["start"]), float(r["end"]), float(r["delay_ms"]), float(r["level_db"]) + float(r["noise_db"])))
found = {"after": defaultdict(list), "before": defaultdict(list)}
for name, codas in seas.items():
    label = []
    for s, e, w, y in codas:
        others = [(a, b) for a, b, v, _ in codas if abs(v - w) > 1]
        if any(a < e and b > s for a, b in others):
            label.append("overlap")
        elif any(0 <= s - b < 5 for a, b in others):
            label.append("after")
        elif any(0 <= a - e < 5 for a, b in others):
            label.append("before")
        else:
            label.append("alone")
    for (s, e, w, y), k in zip(codas, label):
        if k in found:
            near = [(abs(a - s), v) for (a, b, u, v), q in zip(codas, label) if q == "alone" and abs(u - w) < .5 and abs(a - s) < 60]
            if near:
                other = min(near)[1]
                found[k][name, int(s // 60)].append((y > other) - (y < other))
for k, minutes in found.items():
    v = [sum(x) for x in minutes.values()]
    signs = [x for q in minutes.values() for x in q]
    p = (1 + sum(sum(x * random.choice((1, -1)) for x in v) >= sum(v) for _ in range(20000))) / 20001
    print(f"just {k} another: louder {signs.count(1)}, fainter {signs.count(-1)}, minutes {len(v)}, one-sided p {p:.4f}")
