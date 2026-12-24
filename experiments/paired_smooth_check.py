"""Post hoc check for a previous mark inside B's five-second history."""
import csv
from collections import defaultdict
from math import floor
from pathlib import Path
from statistics import mean
import sys

with (Path(sys.argv[1])/'dswp-2014-2016-retagged-maor-2025.csv').open(newline='') as f:
    end = {i: float(r['TsTo'])+sum(float(r[f'ICI{k}']) for k in range(1,5))
           for i,r in enumerate(csv.DictReader(f),2) if int(r['nClicks'])==5}
groups = defaultdict(list)
with open(sys.argv[2]) as f:
    for line in f:
        r=line.split()
        if r[0]=='overall':
            break
        if r[0]=='case' and r[1]!='A':
            age=int(r[8])-floor(10*end[int(r[6])])
            groups[r[3][:3],int(r[9]),0<=age<50].append(float(r[19])-float(r[20]))
for key, gains in sorted(groups.items()):
    print(*key,len(gains),mean(gains))
