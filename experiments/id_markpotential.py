"""Minimum historical date and distinct-block requirements, without scores."""
from collections import defaultdict, Counter
import csv
from hashlib import sha256
from itertools import product, combinations_with_replacement
from pathlib import Path
import sys

here = Path(__file__).resolve().parent


def read(path,sha):
    if sha256(path.read_bytes()).hexdigest()!=sha:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-markpotential-{key}.csv').open('w') as f:
        w=csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def surviving(counts):
    return min((sum(n>int(i==j) for j,n in enumerate(counts)) for i in range(len(counts))),default=0)


def frontier(counts,archive):
    # A third new date always suffices. Additional blocks beyond two
    # per day cannot change survival after one deletion.
    best=[]
    for dates in range(4):
        options=[]
        for new in combinations_with_replacement([1,2],dates):
            for extra in product(*[range(2) if archive and v==1 else range(1) for v in counts]):
                final=[n+m for n,m in zip(counts,extra)]+list(new)
                if surviving(final)>=2:
                    options.append(sum(new)+sum(extra))
        if options and (not best or min(options)<best[-1][1]):
            best.append((dates,min(options)))
    return best


def show(points):
    return ' '.join(f'{d}/{b}' for d,b in points)


clips=read(Path(sys.argv[1]),'991479b4935ab8bba1c9ca80b37be5a6f95d44dc9c734393f954d5986428e8f9')
history=read(Path(sys.argv[2]),'c5d0592ffbb7a0de4718b7e0789da4323116231890d605854d4960cfb96746c3')
original={(r['date'],r['name']):r for r in history if r['omit']=='none'}
active={d for d,a in original}
dates=sorted({r['day'] for r in clips})
names=sorted({r['label'] for r in clips})
assert len(clips)==231 and len(dates)==9 and len(active)==7 and len(names)==5
members=defaultdict(set)
times=defaultdict(set)
for r in clips:
    members[r['component']].add(r['label'])
    times[r['component']].add(r['day'])
assert len(members)==172 and max(map(len,times.values()))==1
cells,totals,panels=[],[],[]
for screen in ('all','unique','pure','both'):
    allowed=[r for r in clips if (screen not in ('unique','both') or r['sets']=='1')
             and (screen not in ('pure','both') or len(members[r['component']])==1)]
    for date,name in product(dates,names):
        earlier=[r for r in clips if r['label']==name and r['day']<date]
        selected=[r for r in allowed if r['label']==name and r['day']<date]
        test=[r for r in clips if r['label']==name and r['day']==date]
        hist=Counter(d for d,c in {(r['day'],r['component']) for r in selected})
        h=[hist[d] for d in sorted(hist)]
        if date in active and screen in ('all','pure'):
            row=original[date,name]
            fields=('dates','blocks','min_dates') if screen=='all' else ('pure_dates','pure_blocks','pure_min')
            assert [int(row[k]) for k in fields]==[len(h),sum(h),surviving(h)]
        new=frontier(h,False)
        archive=frontier(h,True)
        cells.append(dict(screen=screen,date=date,label=name,active=int(date in active),
                          queries=len(test),query_blocks=len({r['component'] for r in test}),
                          returner=int(bool(earlier)),history_clips=len(selected),history_blocks=sum(h),
                          dates=len(h),counts=' '.join(f'{d}/{hist[d]}' for d in sorted(hist)),
                          ordinary=int(len(h)>=2),surviving=surviving(h),current=int(surviving(h)>=2),
                          one_block=int(surviving(h+[1])>=2),one_day_two=int(surviving(h+[2])>=2),
                          new_frontier=show(new),archive_frontier=show(archive)))
    grid=[c for c in cells if c['screen']==screen]
    tasks=[('all',lambda c:c['queries']),('returns',lambda c:c['queries'] and c['returner']),
           ('first',lambda c:c['queries'] and not c['returner']),
           ('early',lambda c:c['queries'] and not c['active']),
           ('chronological',lambda c:c['queries'] and c['active']),
           ('enrolled',lambda c:c['active'] and c['queries'] and c['returner']),
           ('roster',lambda c:c['date']==min(active))]
    for task,include in tasks:
        subset=[c for c in grid if include(c)]
        critical={}
        for c in subset:
            critical.setdefault(c['label'],c)
        for label,c in critical.items():
            assert all(c[k]<=other[k] for other in subset if other['label']==label
                       for k in ('current','one_block','one_day_two'))
            panels.append(dict(screen=screen,task=task,label=label,first_query=c['date'],
                               new=c['new_frontier'],archive=c['archive_frontier']))
        def cost(i):
            plans=[tuple(map(int,c['new_frontier'].split()[i].split('/'))) for c in critical.values()]
            return sum(d for d,b in plans),sum(b for d,b in plans),max(d for d,b in plans)
        n=lambda c:1 if task=='roster' else c['queries']
        cover={k:sum(n(c)*c[k] for c in subset) for k in ('ordinary','current','one_block','one_day_two')}
        a,b,d=cost(0)
        x,y,z=cost(-1)
        totals.append(dict(screen=screen,task=task,n=sum(map(n,subset)),**cover,
                           min_sessions=a,blocks_at_min_sessions=b,calendar=d,
                           min_blocks=y,sessions_at_min_blocks=x,calendar_at_min_blocks=z))
write('cells',cells)
write('panels',panels)
write('summary',totals)
print(*totals[0])
for r in totals:
    print(*r.values())
