"""Post hoc influence and annotation tolerance checks, nominal replay only."""
import csv
from collections import defaultdict
from pathlib import Path
from statistics import mean
import sys

with Path(sys.argv[1], 'dswp-2014-2016-retagged-maor-2025.csv').open(newline='') as f:
    duration = {i: sum(float(r[f'ICI{k}']) for k in range(1,5))
                for i,r in enumerate(csv.DictReader(f),2) if int(r['nClicks']) == 5}
groups = defaultdict(dict)
forced = 0
with open(sys.argv[2]) as stream:
    for line in stream:
        r = line.split()
        if r[0] == 'overall':
            break
        if r[0] != 'case' or r[1] == 'A':
            continue
        a, b, prev_a, prev_b = map(int,(r[2],r[4],r[5],r[6]))
        forced += abs(duration[a]-duration[prev_a]) > 8*.002000000001
        groups[r[1][:3]][b] = float(r[19])-float(r[20])
def gain(skip):
    return mean(mean(g for line,g in rows.items() if line != skip)
                for rows in groups.values())
print('forced',forced,'pooled',mean(g for rows in groups.values() for g in rows.values()))
print('positive after deleting B line',[(i,gain(i)) for rows in groups.values() for i in rows if gain(i)>0])
