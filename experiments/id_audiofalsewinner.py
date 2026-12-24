"""Reconstruct the winning clip before splitting frozen paired rankings."""
from collections import defaultdict
import csv
from hashlib import sha256
from pathlib import Path
from statistics import mean
import sys
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

here = Path(__file__).resolve().parent


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-audiofalsewinner-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


meta = {r['clip']:r for r in read(Path(sys.argv[1])/'id-audioindependence-components.csv',
            '9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')}
data = read(Path(sys.argv[2]),'364a5be522e3604c03deed855a5b71ed32ae0c0e372899bd196788ebff5701f7')
profile = {}
for r in read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8'):
    v = np.array([float(r[f'x{i}']) for i in range(9,39)])
    profile[r['clip']] = v/np.linalg.norm(v)


def score(i,a,b):
    x,y = profile[i]@profile[a],profile[i]@profile[b]
    return ('' if abs(x-y)<=1e-12 else a if x>y else b),max(x,y),abs(x-y)


for r in data:
    q,u = r['query'],r['outsider']
    a,b = r['pair'].split()
    assert {meta[a]['label'],meta[b]['label']}=={r['member'],r['rival']}
    assert meta[q]['label']==r['member'] and meta[u]['label']==r['absent'] not in (r['member'],r['rival'])
    r['clips'] = q,u,a,b
    r['components'] = tuple(meta[i]['component'] for i in r['clips'])
    assert len(set(r['components']))==4
    x,c,g = score(q,a,b)
    y,d,h = score(u,a,b)
    assert int(r['same'])==int(bool(x) and x==y)
    for k,v in [('profile',c-d),('gap',g-h),('level',float(r['level_difference']))]:
        assert abs(v-float(r[k+'_difference']))<=1e-12
        r[k] = float(r[k])
        assert r[k]==(.5 if abs(v)<=1e-12 else int(v>0))
    r['winner'] = meta[x]['label'] if x else ''
    r['stratum'] = ('tie' if not x or not y else 'different' if x!=y
                    else 'correct' if r['winner']==r['member'] else 'wrong')


def balanced(group,k):
    cells = defaultdict(lambda:defaultdict(list))
    for r in group:
        cells[r['day']][r['pair']].append(r[k])
    return mean(mean(mean(v) for v in m.values()) for m in cells.values())


def pack(group,unique=False,bounds=False):
    if not group:
        return 0,'',''
    # Equal component sets cannot be used together. Retain each possible credit.
    options = sorted({(tuple(sorted(r['components']))+((r['day'],) if unique else ()),r['profile']) for r in group})
    cells = [s for s,c in options]
    credit = np.array([c for s,c in options])
    m = np.array([[int(k in s) for s in cells] for k in sorted(set().union(*cells))])
    one = np.ones(len(cells))
    constraints = [LinearConstraint(m,0,1)]

    def solve(obj):
        fit = milp(obj,bounds=Bounds(0,1),integrality=1,constraints=constraints,options={'mip_rel_gap':0})
        assert fit.success and fit.mip_gap<1e-10
        x = np.rint(fit.x)
        assert np.all(m@x<=1) and abs(x@obj-fit.fun)<1e-8
        return x

    size = int(sum(solve(-one)))
    if not bounds:
        return size,'',''
    constraints.append(LinearConstraint(one,size,size))
    lo,hi = solve(credit),solve(-credit)
    assert sum(lo)==sum(hi)==size
    return size,lo@credit/size,hi@credit/size


summary = []
for panel in ('duration','unmixed'):
    batch = [r for r in data if r['panel']==panel]
    assert len(batch)==(7340 if panel=='duration' else 48)
    days = sorted({r[k] for r in batch for k in ('day','earlier')})
    labels = sorted({r[k] for r in batch for k in ('member','rival','absent')})
    for status in ('same','correct','wrong','different','tie'):
        rows = [r for r in batch if r['stratum']==status or (status=='same' and int(r['same']))]
        nd = pack(rows,unique=True)[0] if status in ('correct','wrong','same') else 0
        cuts = [('all','')]
        if status in ('correct','wrong'):
            cuts += [(k,v) for k in ('drop_day','day','earlier') for v in days]
            cuts += [(k,v) for k in ('drop_label','member','absent','winner') for v in labels]
        for field,v in cuts:
            g = [r for r in rows if not v or r.get(field)==v
                 or (field=='drop_day' and v not in (r['day'],r['earlier']))
                 or (field=='drop_label' and v not in (r['member'],r['absent'],r['rival']))]
            item = dict(panel=panel,status=status,cut=field,value=v,n=len(g),
                        days=len({r['day'] for r in g}),pairs=len({r['pair'] for r in g}),
                        queries=len({r['query'] for r in g}),outsiders=len({r['outsider'] for r in g}),
                        clips=len({i for r in g for i in r['clips']}),
                        components=len({i for r in g for i in r['components']}))
            cap,lo,hi = pack(g,bounds=field=='all' and nd>=2) if status in ('same','correct','wrong') else ('','','')
            item.update(capacity=cap,distinct_days=(pack(g,unique=True)[0] if cap!='' else ''),low=lo,high=hi)
            for k in ('profile','level','gap'):
                item[k] = balanced(g,k) if g and nd>=2 else ''
            summary.append(item)
write('summary',summary)

# Independent winner check using differences of squared Euclidean distances.
for r in data:
    if int(r['same']):
        a,b = r['pair'].split()
        for i in r['clips'][:2]:
            chosen = min((a,b),key=lambda j:float(np.sum((profile[i]-profile[j])**2)))
            assert meta[chosen]['label']==r['winner']
