"""Recompute the nonzero rotations explicitly at file level."""
from collections import defaultdict
import csv
from fractions import Fraction as F
from pathlib import Path
from statistics import mean
import sys

here = Path(__file__).parent


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


trains = defaultdict(list)
for r in read(Path(sys.argv[1])/'trains.csv'):
    trains[r['file']+'.flac'].append(r)
files = defaultdict(list)
for r in read(here/'id-trackoverlap-minutes.csv'):
    files[r['file']].append(r)
    lo = int(r['minute'])*60000
    active = []
    for t in trains[r['file']]:
        start,end = [F(t[k+'_s'])*1000 for k in ('start','end')]
        if start<=lo+24000 and end>=lo+36000 and end-start>=36000:
            active.append(t)
    assert len(active)==int(r['all'])
    assert sum(t['echo']=='no' for t in active)==int(r['base'])
    assert sum(t['echo']!='untested' for t in active)==int(r['echoes'])
summary = read(here/'id-trackoverlap-summary.csv')
for p in ('first','vertical'):
    for mode in ('base','strict','echoes','all'):
        by_day = defaultdict(list)
        for group in files.values():
            if group[0]['panel']!=p:
                continue
            r = group[0]
            m = len(group)
            assert m==int(r['n'])
            a = [int(x[mode])>=2 for x in group]
            b = [bool(int(x['apart'])) for x in group]
            scores = [F(sum(a[(i+j)%m]==b[i] for i in range(m)),m) for j in range(m)]
            by_day[r['encounter'],r['day']].append(scores[0]-mean(scores[1:]))
        clusters = defaultdict(list)
        for (encounter,day),values in by_day.items():
            clusters[encounter].append(mean(values))
        calculated = mean(mean(v) for v in clusters.values())
        row, = [x for x in summary if (x['panel'],x['mode'],x['target'],x['control'],x['weight'],x['split'])==
                (p,mode,'apart','shift','encounter','total')]
        assert abs(float(calculated)-float(row['excess']))<1e-9
        print(p,mode,'explicit rotation advantage',round(float(calculated),9))
