"""Post hoc attribution of same-whale disagreements, plus direct loss check."""
import sys
import hashlib
from pathlib import Path
from bisect import bisect_left
from collections import Counter
from math import isfinite
import rdata

path = Path(sys.argv[1])
with path.open('rb') as stream:
    assert hashlib.file_digest(stream, 'sha256').hexdigest() == (
        'aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8')
table = rdata.read_rda(path)['mtab']
minute = 60000


def window(d, t):
    try:
        (x, f), (y, g), (z, _) = (d[t+i*minute] for i in range(3))
    except KeyError:
        return None
    if not all(map(isfinite, (x, y, z, f, g))) or min(f, g) < 0:
        return None
    # Distance of the middle depth outside the interval between endpoints.
    r = max(0, y-max(x, z), min(x, z)-y)
    return r, r if f > 0 and g > 0 else 0


def trace(tag):
    rows = table[table.ind == 'sw19_'+tag]
    return {round(t*1000): (z, f) for t, z, f in
            zip(rows.datetime, rows.depth_first, rows.fluken)}


for tag in ('248', '250'):
    a, b = trace(tag+'a'), trace(tag+'b')
    times = sorted(b)
    counts = Counter()
    offsets = Counter()
    for t in sorted(a):
        i = bisect_left(times, t)
        u = min(times[max(0,i-1):i+1], key=lambda s: (abs(t-s), s))
        if abs(t-u) > minute/2 or min(a[t][0], b[u][0]) < 20:
            continue
        x, y = window(a, t), window(b, u)
        if x is None or y is None:
            continue
        offsets[u-t] += 1
        for j, name in enumerate(('depth', 'with strokes')):
            counts[name, 'both'] += min(x[j], y[j]) > 0
            counts[name, 'either'] += max(x[j], y[j]) > 0
        if (x[1] > 0) != (y[1] > 0):
            counts['both reverse' if min(x[0], y[0]) > 0 else 'only one reverses'] += 1
    print(tag, 'offset ms', offsets, counts)

# Recompute the largest nominal loss using one-based source row numbers.
r = table.iloc[5397-1]
assert r.ind == 'sw19_244a' and table.iloc[6027-1].BUZZ_pres == 1
d = trace('244a')
t = round(r.datetime*1000)
old, recent, actual = (window(d, t+j*minute)[1] for j in (-4, -2, 0))
prior = (old+recent)/2
print('prior, actual, gain', prior, actual, 4*(actual-prior-1))
