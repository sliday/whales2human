"""Rebuild date-of-readiness trajectories from gallery membership."""
from collections import Counter, defaultdict
from datetime import date
import csv
from hashlib import sha256
from pathlib import Path
import sys

here=Path(__file__).resolve().parent


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-markfuture-{key}.csv').open('w') as f:
        out=csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def available(counts,rule):
    h=list(counts)
    if rule=='one':
        return len(h)>=1
    if rule=='two':
        return len(h)>=2
    return len(h)>=3 or (len(h)==2 and min(h)>=2)


def bounds(h):
    if available(h,'robust'):
        return 0,0
    if len(h)==2:
        return 1,1
    if len(h)==1:
        return (1,2) if h[0]>=2 else (2,2)
    return 2,3


def delay(a,b):
    return (date.fromisoformat(b)-date.fromisoformat(a)).days


gallery=read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')
edges=read(Path(sys.argv[1]),'2a9a0c14138c52f5b766816dad8da01102d04c45bfc88bea74ec0f5bfbd84aae')
sets=read(Path(sys.argv[2]),'b549866f27807613b126f7af78eb258afbb83232ff4ac841ba0be1724c1f34da')
times={int(r['clip']):r['day'] for r in gallery}
label={int(r['clip']):r['label'] for r in gallery}
dates=sorted(set(times.values()))
labels=sorted(set(label.values()))
unique=Counter(int(s['clip']) for s in sets)
assert set(unique)==set(times)
block={i:i for i in times}
for e in edges:
    a,b=int(e['a']),int(e['b'])
    assert times[a]==times[b]
    x,y=sorted((block[a],block[b]))
    block={i:x if j==y else j for i,j in block.items()}
assert len(set(block.values()))==172
amount=Counter(block.values())
pure={i:len({label[j] for j in block if block[j]==block[i]})==1 for i in block}
screens={'all':set(times),'both':{i for i in times if unique[i]==1 and pure[i]},
         'singleton':{i for i in times if unique[i]==1 and amount[block[i]]==1}}
rules=('one','two','robust')
grid=[]
for name,selected in screens.items():
    past=defaultdict(list)
    for d in dates:
        for a in labels:
            h=past[a]
            ready={rule:int(available(h,rule)) for rule in rules}
            nd,nb=bounds(h)
            today=[i for i in times if times[i]==d and label[i]==a]
            add=len({block[i] for i in today if i in selected})
            grid.append(dict(screen=name,date=d,label=a,prior_days=len(h),prior_blocks=sum(h),
                             **ready,min_dates=nd,min_blocks=nb,queries=len(today),added=add))
            if add:
                h.append(add)
write('grid',grid)

waits=[]
for name in screens:
    for a in labels:
        series=[r for r in grid if r['label']==a and r['screen']==name]
        first=next(r['date'] for r in series if r['queries'])
        for rule in rules:
            for j,r in enumerate(series):
                if r[rule]:
                    continue
                start=r['date']
                tail=series[j:]
                added=[]
                acquired=''
                for step in tail:
                    if step['added']:
                        added.append(step['added'])
                    before=[t['added'] for t in series[:j] if t['added']]
                    if available(before+added,rule):
                        acquired=step['date']
                        break
                if rule=='robust' and acquired:
                    assert len(added)>=r['min_dates'] and sum(added)>=r['min_blocks']
                gridday=next((x['date'] for x in tail if x[rule]),'')
                query=next((x['date'] for x in tail if x[rule] and x['queries']),'')
                assert gridday==next((d for d in dates if acquired and d>acquired),'')
                missed=sum(x['queries'] for x in tail if not x[rule])
                waits.append(dict(screen=name,label=a,rule=rule,start=start,first=int(first==start),
                                  prior_days=r['prior_days'],acquired=acquired,
                                  days_to_acquisition=delay(start,acquired or dates[-1]),
                                  available=gridday,days_to_grid=delay(start,gridday or dates[-1]),
                                  first_usable=query,days_to_use=delay(start,query or dates[-1]),
                                  missed=missed,today=r['queries'],later_missed=missed-r['queries'],
                                  dates_added=len(added),blocks_added=sum(added),
                                  min_dates=r['min_dates'] if rule=='robust' else '',
                                  min_blocks=r['min_blocks'] if rule=='robust' else ''))
write('waits',waits)
totals=[]
for name in screens:
    for rule in rules:
        for origin in ('first','2005-02-01'):
            w=[r for r in waits if r['screen']==name and r['rule']==rule and
               (r['first'] if origin=='first' else r['start']==origin)]
            entries=[r for r in grid if r['screen']==name and (origin=='first' or r['date']>=origin)]
            assert sum(r['missed'] for r in w)==sum(r['queries'] for r in entries if not r[rule])
            totals.append(dict(screen=name,rule=rule,start=origin,deficits=len(w),
                               acquired=sum(bool(r['acquired']) for r in w),
                               returned=sum(bool(r['first_usable']) for r in w),
                               missed=sum(r['missed'] for r in w),later_missed=sum(r['later_missed'] for r in w),
                               early_missed=sum(r['queries'] for r in entries if not r[rule] and r['date']<'2005-02-01'),
                               queries=sum(r['queries'] for r in entries)))
write('summary',totals)
print(*totals[0])
for row in totals:
    print(*row.values())
