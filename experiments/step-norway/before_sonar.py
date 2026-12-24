"""Keeps the rows of S299R before the first sonar of each tag. Usage: python3 -I before_sonar.py Supplement_data.csv OUT.csv

The mark BP (before exposure) comes back between and after the exposures. So the rows of a tag are cut at its first row of CAS, HPS or MPS sonar.
What follows an approach of the ship without sonar (NS) is kept, since the animals heard no sonar. All programs here run on the cut table unchanged.
"""
import csv
import sys

rows = list(csv.reader(open(sys.argv[1], newline="")))
head, rows = rows[0], rows[1:]
tag, start, kind = head.index("ind"), head.index("sfromtot"), head.index("ExposureType")
first = {}
for r in rows:
    if r[kind] in ("CAS", "HPS", "MPS"):
        first[r[tag]] = min(first.get(r[tag], 1e18), float(r[start]))
kept = [r for r in rows if float(r[start]) < first.get(r[tag], 1e18)]
csv.writer(open(sys.argv[2], "w", newline="")).writerows([head] + kept)
bp = sum(r[kind] == "BP" for r in rows)
print(f"{len({r[tag] for r in rows})} tags, {len(first)} with sonar; rows marked BP {bp}, of these before the first sonar {sum(r[kind] == 'BP' for r in kept)}; kinds of rows kept: " + ", ".join(sorted({r[kind] for r in kept})))
