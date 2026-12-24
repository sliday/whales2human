"""Second calculation for the second plan, no shared code. Usage: series_check.py clall.txt  (standard library)"""
import math
import random
import statistics as st
import sys
from collections import defaultdict

random.seed(2)
times = defaultdict(list)
with open(sys.argv[1]) as f:
    next(f)
    for line in f:
        p = line.split()
        times[p[2].strip('"')].append(float(p[1]))
share = []
for tag, t in times.items():
    t.sort()
    end, mid, run = [], [], []
    for a, b in zip(t, t[1:]):
        g = b - a
        if .2 <= g <= 2.5:
            run.append(g)
            continue
        if g >= 3 and len(run) >= 19:
            for x, y, out in ((run[-2], run[-1], end), (run[-12], run[-11], mid)):
                if .6 < y / x < 1.67 and x != y:
                    out.append(y > x)
        run = []
    if len(end) >= 10 and len(mid) >= 10:
        share.append((st.fmean(end), st.fmean(mid)))
d = [a - b for a, b in share]
draws = sorted(st.fmean(random.choices(d, k=len(d))) for _ in range(2000))
print(f"tags {len(d)}: last gap longer than the one before in {100 * st.fmean(a for a, _ in share):.1f}% of series, in the middle {100 * st.fmean(b for _, b in share):.1f}%, difference {100 * st.fmean(d):+.1f} points ({100 * draws[50]:+.1f} to {100 * draws[1949]:+.1f}), tags above zero {sum(x > 0 for x in d)}")
