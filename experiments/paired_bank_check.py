"""Post hoc breakdown of the frozen zero control on shorter calls only."""
import sys
from collections import defaultdict
from statistics import mean

groups = defaultdict(list)
with open(sys.argv[1]) as f:
    for line in f:
        r = line.split()
        if r[0] == 'overall':
            break
        if r[0] == 'case' and r[1] != 'A' and int(r[9]):
            groups[r[3][:3]].append(tuple(map(float, r[18:21])))
for day, rows in groups.items():
    print(day, len(rows), sum(y > 0 for y, _, _ in rows),
          mean(abs(y) for y, _, _ in rows), mean(base for _, base, _ in rows),
          mean(cue for _, _, cue in rows))
