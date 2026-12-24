"""Post hoc check of the unconditional adjustment on unchanged forecasts."""
from statistics import mean
from collections import defaultdict
import sys

days = defaultdict(list)
with open(sys.argv[1]) as f:
    for line in f:
        r = line.split()
        if r[0] == 'overall':
            break
        if r[0] == 'case' and r[1] != 'A':
            days[r[3][:3]].append((int(r[4]), int(r[9]), *map(float, r[19:23])))
for day, rows in days.items():
    gains = [base-always for _, flag, base, cue, b, always in rows if not flag]
    print(day, len(gains), sum(g > 0 for g in gains), mean(gains))
def advantage(skip):
    return mean(mean(cue-always for line, _, _, cue, _, always in rows if line != skip)
                for rows in days.values())
print('pooled advantage',mean(r[3]-r[5] for rows in days.values() for r in rows))
print('deletion range', min(advantage(r[0]) for rows in days.values() for r in rows),
      max(advantage(r[0]) for rows in days.values() for r in rows))
