"""Post hoc right slope of absolute loss at zero uncapped cue increment."""
from collections import Counter
import sys

total, above, slow = Counter(), Counter(), Counter()
with open(sys.argv[1]) as f:
    for line in f:
        r = line.split()
        if r[0] == 'overall':
            break
        if r[0] != 'case' or r[1] == 'A':
            continue
        day = r[3][:3]
        total[day] += 1
        if int(r[7]):
            a, b, y = map(float, r[14:17])
            m = (a+3*b)/4
            assert m+.02 < .8 and abs(y-m) > 1e-12
            above[day] += y > m
            slow[day] += 1
for d in sorted(total):
    print(d, total[d], above[d], slow[d]-above[d], (slow[d]-2*above[d])/total[d])
