"""After scoring, count simple decreases and inspect depth trends. No new gate."""
from bisect import bisect_left
import csv
from pathlib import Path
import runpy
from statistics import median
import sys

m = runpy.run_path(str(Path(__file__).with_name('run.py')))
S = m['SEC']
data = m['load'](sys.argv[1])
with open('cases.csv') as f:
    rows = list(csv.DictReader(f))

for date, clocks in m['CLOCKS'].items():
    change, sham, depth = [], [], []
    for r in rows:
        if not r['tag'].startswith(date) or r['sham'] != 'ok':
            continue
        a = data[r['tag']]
        i, j = r['pair']
        delay = clocks[i+j]
        first = r['tag'].endswith(i)
        b = data[date+(j if first else i)]
        x = a.starts[int(r['run'])-1]
        u = x-delay if first else x+delay
        for anchor, group in [(u, change), (u-30*S, sham)]:
            p, y = b.pace(anchor), b.pace(anchor+13*S)
            group.append((y-p)/1000)
        assert abs(abs(change[-1])-int(r['base'])/100000) < 1e-8
        lo, hi = bisect_left(b.t, u-10*S), bisect_left(b.t, u)-1
        depth.append(b.z[hi]-b.z[lo])
    print(date, len(change), 'shorter, equal, median ms (real then sham)',
          [(sum(v < 0 for v in group), group.count(0), round(median(group), 4))
           for group in [change, sham]], 'median prior depth change, m', round(median(depth), 2))
