"""Independent recount and post hoc separation of two clock effects.

Run after paired_dive.py verifies the inputs. No data exported.
"""
from bisect import bisect_right
from datetime import datetime, timezone
from math import isfinite
from pathlib import Path
from statistics import median, mean
import sys

import rdata


def matched(t, window_shift, lag_shift):
    # Shift b for window membership and for the start-lag test separately.
    windows = []
    for marks, shift in ((x, 0), (y, window_shift)):
        lo = bisect_right(marks, t-30-shift)
        hi = bisect_right(marks, t-shift)
        seq = marks[lo:hi]
        gaps = [b-a for a, b in zip(seq, seq[1:])]
        if len(seq) < 8 or not .2 <= median(gaps) <= 2:
            return None
        windows.append([(seq[i], gaps[i:i+4]) for i in range(len(seq)-4)])
    for a, g in windows[0]:
        if min(g) <= .2:
            continue
        for b, f in windows[1]:
            if -3 <= b+lag_shift-a < 3 and all(abs(i-j) < .002 for i, j in zip(g, f)):
                return True
    return False


def recount(A, B, window_shift, lag_shift):
    times = sorted(A)
    for t in sorted(B):
        i = bisect_right(times, t)
        if not i or t-times[i-1] >= 60:
            continue
        u = times[i-1]
        if min(A[u], B[t]) <= 20 or any(u-60*j not in A for j in range(3)):
            continue
        if any(t-60*j not in B for j in range(7)):
            continue
        if not matched(t-40, window_shift, lag_shift):
            continue
        last = matched(t-10, window_shift, lag_shift)
        if last is None or t+60 not in B:
            continue
        acc = [abs(B[t+60-j]-2*B[t-j]+B[t-60-j]) for j in (0, 60, 120)]
        residual = acc[0]-mean(acc[1:])
        yield t, not last, abs(residual), abs(residual-5*(not last))


root = Path(sys.argv[1])
m = rdata.read_rda(root/'S160W/Supplementary_data.Rdata')['mtab']
starts = {'241a': 30765.4, '241b': 34995.4, '248a': 16434, '248b': 23020}
clicks = {k: set() for k in starts}
with open(root/'S429C/clall.txt', 'rb') as lines:
    for line in lines:
        if b'sw19_24' in line:
            _, s, tag, z = line.split()
            k = tag.decode()[-5:-1]
            if k in clicks and isfinite(float(z)) and isfinite(float(s)):
                clicks[k].add(float(s)+starts[k])

for day in ('241', '248'):
    x, y = [sorted(clicks[day+k]) for k in 'ab']
    midnight = datetime(2019, 1, 1, tzinfo=timezone.utc).timestamp()+86400*(int(day)-1)
    pressure = []
    for k in 'ab':
        rows = m[m.ind == 'sw19_'+day+k]
        pressure.append({t-midnight: float(z) for t, z in zip(rows.datetime, rows.depth_first)
                         if isfinite(z)})
    print('day, window shift, lag shift, issues, unique times, disruptions')
    for w, l in [(0, 0), (-3, -3), (-3, 0), (0, -3), (3, 3), (3, 0), (0, 3)]:
        cases = []
        for i in (0, 1):
            sample = list(recount(pressure[1-i], pressure[i], w, l))
            if w == l == 0:
                for flag in (True, False):
                    print('first', day+'ab'[i], flag, next((r for r in sample if r[1] == flag), None))
            cases.extend(sample)
        print(day, w, l, len(cases), len({r[0] for r in cases}), sum(r[1] for r in cases))
        if w == l and cases:
            print('errors', *(mean(r[j] for r in cases) for j in (2, 3)))
