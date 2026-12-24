"""Second calculation, no shared code. Usage: check.py clall.txt  (standard library)

Chance that the next gap is a pause of 3 s or more, after a late gap and after another, for each tag.
"""
import random
import statistics as st
import sys
from collections import defaultdict

random.seed(4)
times = defaultdict(list)
with open(sys.argv[1]) as f:
    next(f)
    for line in f:
        p = line.split()
        times[p[2].strip('"')].append(float(p[1]))
ratios, table = [], []
for tag, t in times.items():
    t.sort()
    gaps = [b - a for a, b in zip(t, t[1:])]
    run, count = [], {True: [0, 0], False: [0, 0]}
    for g, after in zip(gaps, gaps[1:]):
        if not .2 <= g <= 2.5:
            run = []
            continue
        if len(run) >= 20:
            late = g > 1.05 * sorted(run[-5:])[2]
            if after >= 3 or .2 <= after <= 2.5:
                count[late][0] += after >= 3
                count[late][1] += 1
        run.append(g)
    a, b = count[True], count[False]
    if a[0] + b[0] >= 10 and a[1] and b[0]:
        table.append((a[0] / a[1], b[0] / b[1], a[0] / (a[0] + b[0]), a[1] / (a[1] + b[1])))
        ratios.append(table[-1][0] / table[-1][1])
draws = sorted(st.median(random.choices(ratios, k=len(ratios))) for _ in range(2000))
print(f"tags {len(ratios)}: a pause follows {100 * st.fmean(x[0] for x in table):.1f}% of late gaps and {100 * st.fmean(x[1] for x in table):.2f}% of others, "
      f"median ratio {st.median(ratios):.1f} ({draws[50]:.1f} to {draws[1949]:.1f}), above 1 in {sum(x > 1 for x in ratios)}; late gaps are {100 * st.fmean(x[3] for x in table):.0f}% of gaps and come before {100 * st.fmean(x[2] for x in table):.0f}% of pauses")
