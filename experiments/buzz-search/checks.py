"""Additional diagnostics after scoring. No refitting or selection."""
from bisect import bisect_left, bisect_right
from pathlib import Path
import runpy
import sys

m = runpy.run_path(str(Path(__file__).with_name('run.py')))
S = m['SEC']
data = m['load'](sys.argv[1])


def local(rec, start, end):
    lo = max(0, bisect_left(rec.t, start)-1)
    hi = bisect_right(rec.t, end)
    if lo == hi:
        return None
    return m['Stream'](list(zip(rec.t[lo:hi], rec.z[lo:hi])))


def pairs(date, off):
    return {(r['pair'], r['tag'], r['run']): r['gain']
            for pair, base in m['CLOCKS'][date].items()
            for r in m['trials'](data, date, pair, base+off)
            if r['sham'] == 'ok'}


for date, clocks in m['CLOCKS'].items():
    checked = 0
    directions = [item for (i, j), off in clocks.items()
                  for item in [(i, j, -off), (j, i, off)]]
    for src, dst, delta in directions:
        a, b = data[date+src], data[date+dst]
        for x in a.starts:
            u = x+delta
            # Retain exactly one predecessor to establish the rapid run boundary.
            aa = local(a, x-10*S, x+S)
            bb = local(b, u-10*S, u+S)
            assert x in aa.starts
            if bb is None:
                assert not b.deep(u)
                continue
            assert m['history'](a, b, x, u) == m['history'](aa, bb, x, u)
            assert b.pace(u) == bb.pace(u)
            # Even inserting a mark at the exact decision cannot alter p.
            # The rapid veto is inclusive and may change at that instant.
            injected = m['Stream'](list(zip(bb.t, bb.z)) + [(u+S, 300)])
            assert injected.pace(u) == bb.pace(u)
            checked += 1
    print(date, 'prefixes with B marks or predecessor', checked)
    ref = pairs(date, 0)
    for shift in (-5, -1, 1, 5):
        alt = pairs(date, shift*S)
        shared = ref.keys() & alt.keys()
        flipped = sorted(k for k in shared if ref[k]*alt[k] < 0)
        print(shift, 'lost/added/reversed', len(ref)-len(shared), len(alt)-len(shared),
              len(flipped), 'first reversal', flipped[:1])
