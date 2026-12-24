"""Reallocate review budgets on frozen natural BLE timing calls."""
from pathlib import Path
from statistics import median
import csv
import sys

here = Path(__file__).resolve().parent
fwd,rev = map(Path,sys.argv[1:])


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def write(name,items):
    with (here/f'id-blockquota-{name}.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=items[0],lineterminator='\n')
        w.writeheader()
        w.writerows(items)


rows=[]
for panel,name in [('transfer','weakrecover'),('interior','weakmask'),('both','weakreverse')]:
    back=panel=='both'
    src=rev/'id-weakreverse-decisions.csv' if back else fwd/f'id-{name}-calls.csv'
    for v in read(src):
        if v.get('kind')=='mask':
            continue
        called=bool(v['winner'])
        rows.append(dict(direction='reverse' if back else 'forward',panel=v.get('panel',panel),
                         day=v['day'],file=v['file'],window=int(v['block']),sample=int(v['sample']),
                         outside=int(v['kind']=='outside') if back else int(v['outsider']),
                         timing=int(called),hit=int(v['hit'] or 0),
                         winner=float(v['winner']) if called else None,
                         batch=int(v['keep_winner'] or 0)))
assert len(rows)==len({(r['file'],r['sample']) for r in rows})==1351
cuts={}
for v in read(rev/'id-reversehistory-cuts.csv'):
    if v['omit']!='none':
        continue
    d,w=v['day'],v['direction']
    scores=[r['winner'] for r in rows if r['timing'] and r['direction']==w and r['day']<d]
    cuts[d,w]=median(scores) if scores else None
    assert len(scores)==int(v['calls'])
    assert (not v['cutoff'] and not scores) or abs(float(v['cutoff'])-cuts[d,w])<1e-10
for v in rows:
    threshold=cuts[v['day'],v['direction']]
    v['threshold']=threshold
    v['prior']=int(threshold is not None and v['timing'] and v['winner']>=threshold)
    v['local']=v['matched']=0

for name in sorted({v['file'] for v in rows}):
    part=[r for r in rows if r['file']==name]
    active=sorted([r for r in part if r['timing']],key=lambda r:(-r['winner'],r['sample']))
    for i in sorted({r['window'] for r in part}):
        order=[r for r in active if r['window']==i]
        n=len(order)
        for v in part:
            if v['window']==i:
                v['offers']=n
                v['size']='0' if not n else '1' if n==1 else '2-3' if n<=3 else '4+'
        for v in order[:n//2]:
            v['local']=1
    total=sum(v['local'] for v in active)
    for i,r in enumerate(active):
        assert r['batch']==int(i<len(active)//2)
        r['matched']=int(i<total)
write('calls',rows)


def blocks(part):
    return {(r['file'],r['window']) for r in part}


def stats(part,m):
    yes=[v for v in part if v[m]]
    prev=[v for v in part if v['batch']]
    return dict(blocks=len(blocks(part)),known=sum(1-v['outside'] for v in part),
                outsiders=sum(v['outside'] for v in part),calls=sum(v['timing'] for v in part),
                method=m,kept=len(yes),hits=sum(v['hit'] for v in yes),
                wrong=sum(1-v['outside']-v['hit'] for v in yes),
                outside=sum(v['outside'] for v in yes),
                lost_hits=sum(v['hit'] and not v[m] for v in prev),
                new_hits=sum(v['hit'] and not v['batch'] for v in yes),
                blocks_lost=len(blocks(prev)-blocks(yes)),blocks_added=len(blocks(yes)-blocks(prev)))


summary=[]
for direction in ('forward','reverse'):
    for panel in ('transfer','interior'):
        sub=[v for v in rows if (v['direction'],v['panel'])==(direction,panel)]
        days=sorted({v['day'] for v in sub})
        for u in ['all','cold','history']+days+['-'+d for d in days]+['0','1','2-3','4+']:
            part=[v for v in sub if u in ('all',v['day'],v['size'],'cold' if v['threshold'] is None else 'history')
                  or (u.startswith('-') and u[1:]!=v['day'])]
            for m in ['batch','local','matched','prior']:
                z=dict(direction=direction,panel=panel,unit=u,**stats(part,m))
                if not summary:
                    print(*z.keys())
                if u in ('all','history','cold'):
                    print(*z.values())
                summary.append(z)
write('details',summary)
