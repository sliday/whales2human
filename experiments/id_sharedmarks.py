"""Count exact and partial reuse of matched click windows on S07."""
from collections import defaultdict
import csv
from itertools import combinations
from pathlib import Path

here = Path(__file__).resolve().parent
with (here/'id-pooledlag-features.csv').open() as f:
    rows = {int(r['clip']):r for r in csv.DictReader(f)}
with (here/'id-sharedmarks-anchors.csv').open() as f:
    marks = [{k:int(v) for k,v in r.items()} for r in csv.DictReader(f)]
assert {m['clip'] for m in marks}==set(rows)
assert len({(m['clip'],m['mark']) for m in marks})==len(marks)
groups = defaultdict(set)
for m in marks:
    m['time'] = m['local']+m['offset']
    groups[m['component']].add(m['clip'])
    m.update({k:rows[m['clip']][k] for k in ('label','day')})

aligned = [pair for members in groups.values() for pair in combinations(sorted(members),2)]
print('components pairs different_label_pairs cross_date_pairs',len(groups),len(aligned),
      sum(rows[i]['label']!=rows[j]['label'] for i,j in aligned),
      sum(rows[i]['day']!=rows[j]['day'] for i,j in aligned))
print('anchors unique_windows constant',len(marks),len({m['window'] for m in marks}),
      sum(not m['variable'] for m in marks))

events = []
flags = defaultdict(set)
for i,j in combinations(range(len(marks)),2):
    a,b = marks[i],marks[j]
    same_clock = a['component']==b['component']
    dt = b['time']-a['time'] if same_clock else None
    identical = a['window']==b['window'] and a['variable']
    if dt==0:
        assert a['window']==b['window']
    if not identical and (dt is None or abs(dt)>=441):
        continue
    different = a['label']!=b['label']
    partial = dt is not None and 0<abs(dt)<441
    contains = partial and abs(dt)<=352
    for kind,yes in [('exact',identical),('partial',partial),('contains',contains)]:
        if yes:
            flags[different,kind].update((i,j))
    events.append(dict(clip1=a['clip'],mark1=a['mark'],clip2=b['clip'],mark2=b['mark'],
                       different=int(different),delta=dt,exact=int(identical),partial=int(partial),
                       contains=int(contains),cross_date=int(a['day']!=b['day'])))

with (here/'id-sharedmarks-pairs.csv').open('w') as f:
    out = csv.DictWriter(f,fieldnames=list(events[0]),lineterminator='\n')
    out.writeheader()
    out.writerows(events)
for different in (False,True):
    subset = [e for e in events if e['different']==different]
    print('different',different,'clock_ties',sum(e['delta']==0 for e in subset),
          'cross_date',sum(e['cross_date'] for e in subset))
    print('kind mark_pairs crop_pairs distinct_marks distinct_clips')
    for kind in ('exact','partial','contains'):
        v = [e for e in subset if e[kind]]
        idx = flags[different,kind]
        print(kind,len(v),len({(e['clip1'],e['clip2']) for e in v}),len(idx),
              len({marks[i]['clip'] for i in idx}))

print('cross-label marks clips, each of total exact partial contains')
for field in ('day','label'):
    for value in sorted({m[field] for m in marks}):
        idx = {i for i,m in enumerate(marks) if m[field]==value}
        sets = [idx]+[idx & flags[True,k] for k in ('exact','partial','contains')]
        print(value,*(f"{len(s)} {len({marks[i]['clip'] for i in s})}" for s in sets))
print('collision clips',sorted({marks[i]['clip'] for i in flags[True,'exact']}))
