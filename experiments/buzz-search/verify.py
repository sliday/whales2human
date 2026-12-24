"""Independent nominal recount using vectorized run boundaries and local slices."""
import csv
from decimal import Decimal
import hashlib
import sys
import numpy as np

with open('cases.csv') as f:
    cases = {(r['pair'], r['tag'], int(r['run'])): r for r in csv.DictReader(f)}
source = {}
stems = {b'pm13_061', b'sw18_140', b'sw19_241', b'sw03_253', b'sw19_255', b'sw19_259'}
with open(sys.argv[1], 'rb') as f:
    assert hashlib.file_digest(f, 'sha256').hexdigest() == (
        '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2')
    f.seek(0)
    for line in f:
        if line.split()[2][1:-2] in stems:
            _, s, k, z = line.decode().replace('"', '').split()
            source.setdefault(k, []).append((round(Decimal(s)*1000000), float('nan' if z == 'NA' else z)))


def clock(tag, delay):
    t, z = zip(*sorted(source[tag], key=lambda v: v[0]))
    return np.array(t, dtype='int64') + delay, np.asarray(z)


def window(rec, center):
    t, z = rec
    i, j = t.searchsorted([center-22000000, center+13000001])
    dt = t[max(i-1, 0):j]-center
    depths = z[max(i-1, 0):j]
    gap = np.diff(dt)
    def mid(x):
        take = ((dt[:-1] >= x) & (dt[1:] < x+10000000) &
                (gap >= 250000) & (gap <= 1500000))
        return np.median(gap[take]) if take.sum() >= 5 else None
    prior = mid(-10000000)
    valid = (prior is not None and dt[dt < 0][-1] >= -2000000
             and depths[dt < 0][-1] >= 300)
    ends = dt[1:][(gap > 0) & (gap < 50000)]
    veto = ends[(ends >= -5000000) & (ends <= 13000000)]
    return valid, prior, mid(3000000), veto, mid(-20000000)


def evaluate(a, b, t, earlier):
    ok, _, _, af, _ = window(a, t)
    ready, p, y, bf, old = window(b, t)
    if not ok or not ready or (bf <= 1000000).any() or (earlier and af.size) or y is None:
        return None
    residual = y - p
    base = round(abs(residual)*100)
    speed = round(abs(100*residual+2*p))
    return base, speed, base-speed, int(old is not None and p >= old), int(not bf.size)


delays = dict(pm13_061={'a': 0, 'b': 2700}, sw18_140={'a': 0, 'b': 2093.46},
              sw19_241={'a': 0, 'b': 4230.11}, sw03_253={'a': 0, 'b': 582.55, 'c': 2363.91},
              sw19_255={'b': 0, 'c': 3092}, sw19_259={'a': 0, 'b': 3804})
for date, delay in delays.items():
    streams = {k: clock(date+k, round(v*1000000)) for k, v in delay.items()}
    gains = []
    for c, d in [(i, j) for i in streams for j in streams if i != j]:
        a, b = streams[c], streams[d]
        intervals = np.diff(a[0])
        cuts = np.r_[0, np.flatnonzero((intervals <= 0) | (intervals >= 50000))+1, len(a[0])]
        next_time = -np.inf
        for seq, t in enumerate(a[0][cuts[:-1][np.diff(cuts) >= 11]], 1):
            row = cases.pop((''.join(sorted(c+d)), date+c, seq))
            if t < next_time:
                assert row['real'] == 'thin'
                continue
            next_time = t+30000000
            r = evaluate(a, b, t, False)
            assert bool(r) == (row['real'] == 'ok')
            if r:
                assert r[:3] == tuple(int(row[k]) for k in ('base', 'cue', 'gain'))
                sh = evaluate(a, b, t-30000000, True)
                assert bool(sh) == (row['sham'] == 'ok')
                if sh:
                    assert sh[2] == int(row['sham_gain'])
                    assert r[3:] == (int(row['stable']), int(row['clean']))
                    gains.append([r[2], r[2]-sh[2]])
    print(date, len(gains), np.round(np.mean(gains, axis=0)/100000, 5))
assert not cases
