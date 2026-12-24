"""Post hoc check between integer seconds near the Ward tag-on difference."""
from bisect import bisect_right
from pathlib import Path
from statistics import mean
import runpy
import sys

g = runpy.run_path(str(Path(__file__).with_name('gulf_bend.py')))
a, b = g['load'](sys.argv[1])
A, B = sorted(a), sorted(b)
history, change = {}, {}
for t in range(20, int(B[-1])+1, 20):
    past = g['depths'](t, B, b)
    count = bisect_right(B, t) - bisect_right(B, t-10)
    if past and count >= 3:
        history[t] = past[-1], past[-1]-past[0], count
pairs = list(g['match'](history))
for t in history:
    future = g['depths'](t+10, B, b)
    if future:
        change[t] = (g['bend'](future), g['bend'](g['depths'](t, B, b)))

# Only a mark crossing a bin boundary can change the two counts.
lo, hi = 25020, 25140
edges = {lo, hi}
for t, u in pairs:
    for s in (t, u):
        for end in (s-10, s-5, s):
            edges.update(x-end for x in A[bisect_right(A,lo+end):bisect_right(A,hi+end)])
edges = sorted(edges)


def assess(d):
    kept = []
    for t, u in pairs:
        x, y = g['cue'](A, t+d), g['cue'](A, u+d)
        if x is None or y is None or x == y or t not in change or u not in change:
            continue
        kept.append((t,u) if x else (u,t))
    if len(kept) < 10 or max(map(max,kept))-min(map(min,kept)) < 600:
        return 'unsupported'
    raw, prior = [mean(change[t][j]-change[u][j] for t,u in kept) for j in (0,1)]
    if raw-prior <= 0:
        return 'adjusted nonpositive'
    return 'both positive' if raw > 0 else 'adjusted only'


width = {}
for x,y in zip(edges, edges[1:]):
    label = assess((x+y)/2)
    width[label] = width.get(label,0) + y-x
    if x <= 25080 < y:
        print('interval at nominal offset', x, y, label)
print('intervals', len(edges)-1)
print('seconds by result', {k:round(v,6) for k,v in width.items()})
