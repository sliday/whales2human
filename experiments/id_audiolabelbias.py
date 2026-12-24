"""Reciprocal membership with a common third-label reference."""
from collections import defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from statistics import mean
import sys
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

here = Path(__file__).resolve().parent
inputs = Path(sys.argv[1])


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-audiolabelbias-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


meta = {r['clip']:r for r in read(inputs/'id-audioindependence-components.csv',
            '9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')}
data = read(Path(sys.argv[2]),'364a5be522e3604c03deed855a5b71ed32ae0c0e372899bd196788ebff5701f7')
dc = dict(enumerate(read(inputs/'S01/DominicaCodas.csv',
            '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'),2))
dur = {i:Decimal(dc[int(r['line'])]['Duration']) for i,r in meta.items()}


def describe(group):
    return dict(n=len(group),queries=len({t[:2] for t in group}),
                days=len({meta[t[0]]['day'] for t in group}),
                earlier=len({meta[t[2]]['day'] for t in group}),
                common=len({t[4] for t in group}),
                clips=len({i for t in group for i in t}),
                components=len({meta[i]['component'] for t in group for i in t}))


def pack(group,unique=False,credit=None):
    if not group:
        return 0,'',''
    options = sorted({(tuple(sorted(meta[i]['component'] for i in t))+
                       ((meta[t[0]]['day'],) if unique else ()),credit[t] if credit else 0)
                      for t in group})
    cells = [s for s,c in options]
    scores = np.array([c for s,c in options])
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
    if credit is None:
        return size,'',''
    constraints.append(LinearConstraint(one,size,size))
    lo,hi = solve(scores),solve(-scores)
    assert sum(lo)==sum(hi)==size
    return size,int(lo@scores),int(hi@scores)


support,panels = [],{}
for panel in ('duration','unmixed'):
    rows = [r for r in data if r['panel']==panel]
    index = defaultdict(dict)
    for r in rows:
        a,c = sorted(r['pair'].split(),key=lambda i:meta[i]['label']!=r['member'])
        q,u = r['query'],r['outsider']
        assert meta[q]['day']==meta[u]['day']==r['day']>meta[a]['day']==meta[c]['day']==r['earlier']
        assert meta[q]['label']==meta[a]['label']==r['member']
        assert meta[u]['label']==r['absent'] and meta[c]['label']==r['rival']
        assert len({r['member'],r['absent'],r['rival']})==3 and a not in index[q,u,c]
        index[q,u,c][a] = r
    combos = {(q,u,a,b,c):(x,y) for (q,u,c),bank in index.items()
              if meta[q]['label']<meta[u]['label'] for a,x in bank.items()
              for b,y in index.get((u,q,c),{}).items()}
    assert len(combos)==sum(len(bank)*len(index.get((u,q,c),{})) for (q,u,c),bank in index.items())//2
    for stage,test in [('reciprocal',lambda t:True),
                       ('components',lambda t:len({meta[i]['component'] for i in t})==5),
                       ('duration',lambda t:max(dur[i] for i in t)<=Decimal('1.10')*min(dur[i] for i in t))]:
        combos = {t:v for t,v in combos.items() if test(t)}
        support.append(dict(panel=panel,original=len(rows),stage=stage,**describe(combos)))
    unique = pack(combos,True)[0]
    panels[panel] = combos,unique
    print(panel,support[-3:],unique)
write('support',support)


def outcome(x,y,metric):
    a,b = float(x[metric]),float(y[metric])
    if .5 in (a,b):
        return 'tie'
    if a==b:
        return 'correct' if a else 'reversed'
    return 'prefer_low' if a else 'prefer_high'


def balanced(group,credit):
    cells = defaultdict(lambda:defaultdict(list))
    for t in group:
        cells[meta[t[0]]['day']][t[:2]].append(credit[t])
    return mean(mean(mean(v) for v in m.values()) for m in cells.values())


summary = []
for panel,(combos,unique) in panels.items():
    cuts = [('all','')]
    for field in ('day','label'):
        cuts += [('drop_'+field,v) for v in sorted({meta[i][field] for t in combos for i in t})]
    for field in ('day','label'):
        cuts += [(field,v) for v in sorted({meta[t[0]][field] if field=='day' else meta[t[4]][field] for t in combos})]
    for field,v in cuts:
        group = [t for t in combos if not v or (field=='day' and meta[t[0]]['day']==v)
                 or (field=='label' and meta[t[4]]['label']==v)
                 or (field.startswith('drop_') and all(meta[i][field[5:]]!=v for i in t))]
        cap = pack(group)[0]
        nd = pack(group,True)[0]
        for metric in ('profile','level','gap'):
            row = dict(panel=panel,cut=field,value=v,metric=metric,**describe(group),capacity=cap,distinct_days=nd)
            for state in ('correct','reversed','prefer_low','prefer_high','tie'):
                hits = {t:int(outcome(*combos[t],metric)==state) for t in group} if unique>=2 else {}
                row[state+'_count'] = sum(hits.values()) if hits else ''
                row[state] = balanced(group,hits) if hits else ''
                if state=='correct':
                    row['low'],row['high'] = pack(group,credit=hits)[1:] if hits and field=='all' else ('','')
            summary.append(row)
write('summary',summary)

# Independent check of the reciprocal cosine differences directly from profiles.
profiles = {}
for r in read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8'):
    vec = np.array([float(r[f'x{i}']) for i in range(9,39)])
    profiles[r['clip']] = vec/np.linalg.norm(vec)


def best(i,a,c):
    return max(profiles[i]@profiles[a],profiles[i]@profiles[c])


for combos,unique in panels.values():
    if unique>=2:
        for (q,u,a,b,c),(x,y) in combos.items():
            assert abs(best(q,a,c)-best(u,a,c)-float(x['profile_difference']))<=1e-12
            assert abs(best(u,b,c)-best(q,b,c)-float(y['profile_difference']))<=1e-12
