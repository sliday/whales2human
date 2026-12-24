"""Post hoc count of windows surviving the exclusion around marked calls."""
import csv
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
import sys

marks = defaultdict(list)
with (Path(sys.argv[1]) / 'dswp-2014-2016-retagged-maor-2025.csv').open(newline='') as f:
    for r in csv.DictReader(f):
        start = Decimal(r['TsTo'])
        marks[r['Tag'][2:]].append((start-Decimal('.8'), start+Decimal(r['Duration'])+Decimal('.8')))


def usable(tag, end):
    nearby = [(a, b) for a, b in marks[tag] if 10*a <= end and 10*b >= end-50]
    for t in (end-25, end):
        times = (Decimal(2*k-1)/20 for k in range(t-23, t+1))
        if sum(not any(a <= x <= b for a, b in nearby) for x in times) < 8:
            return False
    return True


cases = []
with open(sys.argv[2]) as output:
    for line in output:
        r = line.split()
        if r[0] == 'overall':
            break
        if r[0] == 'case' and r[1] != 'A':
            a, b = r[1], r[3]
            t, ja, jb = map(int, r[7:10])
            cases.append((usable(a, ja-50), usable(b, jb-50), usable(a, ja),
                          usable(b, jb), usable(b, t+50)))
print('N usable_A0 B0 A B outcome', len(cases), *map(sum, zip(*cases)))
print('all histories usable, outcome usable, N')
for key, n in sorted(Counter((all(c[:4]), c[4]) for c in cases).items()):
    print(*key, n)
