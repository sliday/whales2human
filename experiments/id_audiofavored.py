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
    with (here/f'id-audiofavored-{key}.csv').open('w',newline='') as f:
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


def balanced(group,credit):
    cells = defaultdict(lambda:defaultdict(list))
    for t in group:
        cells[meta[t[0]]['day']][t[:2]].append(credit[t])
    return mean(mean(mean(v) for v in m.values()) for m in cells.values())


profiles = {}
for r in read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8'):
    vec = np.array([float(r[f'x{i}']) for i in range(9,39)])
    profiles[r['clip']] = vec/np.linalg.norm(vec)


def sign(d):
    return 0 if abs(d)<=1e-12 else 1 if d>0 else -1


def preference(d,e):
    return {(1,-1):'correct',(-1,1):'reversed',(1,1):'Q',(-1,-1):'U'}.get((sign(d),sign(e)),'tie')


def classify(t,pair):
    q,u,a,b,c = t
    matrix = np.array([[profiles[i]@profiles[j] for j in (a,b,c)] for i in (q,u)])
    opt = matrix[:,:2]
    bonus = np.maximum(0,matrix[:,2:]-opt)
    full = np.maximum(opt,matrix[:,2:])
    d,e = full[0]-full[1]
    assert abs(d-float(pair[0]['profile_difference']))<=1e-12
    assert abs(e+float(pair[1]['profile_difference']))<=1e-12
    np.testing.assert_allclose(full[0]-full[1],opt[0]-opt[1]+bonus[0]-bonus[1],atol=1e-12,rtol=0)
    old = preference(d,e)
    new = preference(*(opt[0]-opt[1]))
    favorite = old in ('Q','U')
    same_ref = sign(opt[0,0]-opt[0,1])*sign(opt[1,0]-opt[1,1])
    rec = dict(full=old,alone=new,favorite=favorite,
               preserved=favorite and old==new,created=favorite and old!=new,
               removed=new in ('Q','U') and old!=new,alone_favorite=new in ('Q','U'),
               both_choose_one=same_ref==1,both_choose_one_favorite=favorite and same_ref==1,
               both_choose_one_preserved=old==new and favorite and same_ref==1,
               reference_tie=same_ref==0)
    choices = [[sign(matrix[i,2]-matrix[i,j]) for i in range(2)] for j in range(2)]
    for k,target in [('both_C',1),('both_changing',-1)]:
        rec[k] = mean(int(x==y==target) for x,y in choices)
        rec[k+'_favorite'] = rec[k]*favorite
    rec['split'] = mean(int(x*y<0) for x,y in choices)
    rec['choice_tie'] = mean(int(x*y==0) for x,y in choices)
    assert all(int(x==y!=0)==int(r['same']) for (x,y),r in zip(choices,pair))
    for k in range(3):
        rec[f'favorite_C_{k}'] = favorite and sum(z[int(old=='U')]==1 for z in choices)==k
    rec['agrees_C'] = favorite and sign(matrix[0,2]-matrix[1,2])==(1 if old=='Q' else -1)
    return rec


combos,unique = panels['duration']
assert len(combos)==1697 and unique==2 and not panels['unmixed'][0]
detail = {t:classify(t,v) for t,v in combos.items()}
summary,transitions = [],[]
cuts = [('all','')]
for field in ('day','label'):
    cuts += [('drop_'+field,v) for v in sorted({meta[i][field] for t in combos for i in t})]
cuts += [('day',v) for v in sorted({meta[t[0]]['day'] for t in combos})]
for field,v in cuts:
    group = [t for t in combos if not v or (field=='day' and meta[t[0]]['day']==v)
             or (field.startswith('drop_') and all(meta[i][field[5:]]!=v for i in t))]
    cap = pack(group)[0]
    nd = pack(group,True)[0]
    for k in list(next(iter(detail.values())))[2:]:
        hits = {t:float(detail[t][k]) for t in group}
        chosen = [t for t in group if hits[t]]
        out = dict(cut=field,value=v,measure=k,n=len(group),raw=sum(hits.values()),
                   weighted=balanced(group,hits) if group else '',capacity=cap,distinct_days=nd,
                   positive_capacity='',positive_days='',low='',high='')
        if k in ('favorite','preserved','created'):
            out.update(positive_capacity=pack(chosen)[0],positive_days=pack(chosen,True)[0])
            if not v:
                out['low'],out['high'] = pack(group,credit=hits)[1:]
        summary.append(out)
    for old,new in sorted({(detail[t]['full'],detail[t]['alone']) for t in group}):
        hits = {t:int((detail[t]['full'],detail[t]['alone'])==(old,new)) for t in group}
        chosen = [t for t in group if hits[t]]
        transitions.append(dict(cut=field,value=v,full=old,alone=new,**describe(chosen),
                                weighted=balanced(group,hits),capacity=pack(chosen)[0],
                                distinct_days=pack(chosen,True)[0]))
write('summary',summary)
write('transitions',transitions)

# Independent check of changing-only outcomes using nearest normalized vectors.
for (q,u,a,b,c),r in detail.items():
    def d(i,j):
        return np.linalg.norm(profiles[i]-profiles[j])
    assert preference(d(u,a)-d(q,a),d(u,b)-d(q,b))==r['alone']
    assert preference(min(d(u,a),d(u,c))-min(d(q,a),d(q,c)),
                      min(d(u,b),d(u,c))-min(d(q,b),d(q,c)))==r['full']
