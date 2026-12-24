"""Unanimous historical and current lag decisions."""
from collections import defaultdict, Counter
from hashlib import sha256
from pathlib import Path
from statistics import median
from fractions import Fraction as F
import csv
import sys
import numpy as np

here = Path(__file__).resolve().parent


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-audioguardunanimous-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        for row in rows:
            out.writerow({k:round(float(v),9) if isinstance(v,F) else v for k,v in row.items()})



inputs = Path(sys.argv[1])


def study(key,name,digest):
    return read((Path(sys.argv[1]) if key in ('audioscreen','audiolink','audiorhythmguard','audiorhythmtransfer','markambiguity','pcmshort','audioindependence') else here)/f'id-{key}-{name}.csv',digest)


sets = study('markambiguity','sets','b549866f27807613b126f7af78eb258afbb83232ff4ac841ba0be1724c1f34da')
slots = study('audiopeakcut','slots','2db73a304050460a87541c3831e0a58067de09961b409705ac3b7e946ece22f3')
meta = {r['clip']:r for r in read(inputs/'id-audioindependence-components.csv','9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')}
source = study('audiolink','triples','0577b6c6125720a7870f119520cc6578798a120e04d190298ebc6c2a0d6008fd')
screen = study('audioscreen','clips','ceda78799c10096e0b46d2cd72505e86df4b8a5ae3fc52bf4485824325e4a427')
clean = {r['clip'] for r in screen if r['keep']=='1'}
day,name,block = ({i:r[k] for i,r in meta.items()} for k in ('day','label','component'))
assert len(set(zip(day.values(),block.values())))==len(set(block.values()))
from itertools import product
from scipy.optimize import Bounds, LinearConstraint, milp
base = {r['clip']:int(r['lag']) for r in sets if int(r['chosen'])}
domain = {i:sorted({int(r['lag']) for r in sets if r['clip']==i}) for i in base}
hist = defaultdict(list)
for r in source:
    q,a,b = ids = (r['query'],r['same'],r['rival'])
    if set(ids)<=clean:
        assert day[a]==day[b]<day[q] and name[q]==name[a]!=name[b]
        hist['duration'].append(ids)
        if r['mixed']=='0':
            hist['unmixed'].append(ids)
assert len(hist['duration'])==2656 and len(hist['unmixed'])==109
prior = {(r['panel'],r['query'],r['pair']):r for r in study('audioguardties','slots',
         '61433bd966fdc651a6be0456409047a1ad983e0aa14bc99c7203f504bd6e540f')}
cache = {}
rows,resources = [],{}
for r in slots:
    if not int(r['available']):
        continue
    panel,q,d = r['panel'],r['clip'],r['day']
    a,b = r['pair'].split()
    ids = q,a,b
    used = frozenset(block[i] for i in ids)
    assert len(used)==3 and d==day[q]>day[a]==day[b]
    key = panel,d,tuple(sorted([block[a],block[b]]))
    if key not in cache:
        dates = defaultdict(list)
        for t in hist[panel]:
            if day[t[0]]<d and not set(key[2]).intersection(block[i] for i in t):
                dates[day[t[0]]].append(t)
        assert len(dates)>=2
        past = sorted({i for g in dates.values() for t in g for i in t})
        assert all(day[i]<d for i in past)
        varying = [i for i in past if len(domain[i])>1]
        lags = np.zeros(363,int)
        for i in past:
            lags[int(i)] = base[i]
        choices = list(product(*(domain[i] for i in varying)))
        original = choices.index(tuple(base[i] for i in varying))
        z = np.tile(lags,(len(choices),1))
        z[:,list(map(int,varying))] = choices
        daily = []
        for g in dates.values():
            u,v,w = (z[:,col] for col in np.array(g,int).T)
            daily.append(np.median(np.minimum(abs(u-v),abs(u-w)),axis=1))
        cuts = np.median(daily,axis=0)
        cache[key] = (set(cuts),cuts[original],frozenset(block[i] for i in past),
                      ' '.join(sorted(dates)),sum(map(len,dates.values())),len(choices))
    cuts,cut0,history,cal,n,scenarios = cache[key]
    assert cal==r['history'] and n==int(r['trials']) and cut0==-float(r['peak_cut'])
    # Distinct PCM components imply no clip is in both calibration and evaluation.
    assert history.isdisjoint(used)
    def decide(values,cut):
        x,y,z = values
        l,h = abs(x-y),abs(x-z)
        return '-' if l==h or min(l,h)>cut else name[a if l<h else b]

    baseline = decide([base[i] for i in ids],cut0)
    assert baseline==(r['peak_winner'] if int(r['peak_accept']) else '-')
    choices = list(product(*(domain[i] for i in ids)))
    fixed = {decide(v,cut0) for v in choices}
    assert fixed==set(prior[panel,q,r['pair']]['offers'].split())
    both = {decide(v,c) for v in choices for c in cuts}
    assert baseline in fixed and fixed<=both
    def unanimous(v):
        return next(iter(v)) if len(v)==1 else '-'
    rows.append(dict(panel=panel,day=d,clip=q,pair=r['pair'],role=r['role'],label=r['label'],
                     cal_options=scenarios,eval_options=len(choices),min_distance=min(cuts),max_distance=max(cuts),
                     baseline=baseline,fixed=unanimous(fixed),recal=unanimous(both),
                     possible=' '.join(sorted(both))))
    resources[panel,q,r['pair']] = (used,used|history)
write('slots',rows)


def outcome(r,m):
    if r[m]=='-':
        return 'hold'
    if r[m]==r['label']:
        return 'hit'
    return 'wrong' if r['role']=='query' else 'false'


def pack(group,index):
    unique = {}
    for r in group:
        key = r['panel'],r['clip'],r['pair']
        unique.setdefault(resources[key][index],key)
    if not unique:
        return []
    sets = list(unique)
    if set.intersection(*(set(s) for s in sets)):
        return [unique[sets[0]]]
    elements = sorted(set.union(*(set(s) for s in sets)))
    matrix = np.array([[int(k in s) for s in sets] for k in elements])
    result = milp(-np.ones(len(sets)),integrality=1,bounds=Bounds(0,1),
                  constraints=LinearConstraint(matrix,0,1),options={'mip_rel_gap':0})
    assert result.success and abs(result.mip_dual_bound-result.fun)<1e-6, result
    chosen = [s for s,v in zip(sets,result.x) if v>.5]
    assert len(chosen)==round(-result.fun)
    assert sum(map(len,chosen))==len(set.union(*(set(s) for s in chosen)))
    return [unique[s] for s in chosen]


summary,witness = [],[]
for panel,n in [('duration',1753),('unmixed',34)]:
    sample = [r for r in rows if r['panel']==panel]
    assert len(sample)==n
    groups = [('all','all',sample)]
    for k in ('day','clip'):
        groups.extend((k,j,[r for r in sample if r[k]==j]) for j in sorted({r[k] for r in sample}))
    for split,value,group in groups:
        for mode in ('baseline','fixed','recal'):
            issued = [r for r in group if r[mode]!='-']
            counts = Counter(outcome(r,mode) for r in group)
            item = dict(panel=panel,split=split,value=value,mode=mode,slots=len(group),
                        clips=len({r['clip'] for r in group}),issues=len(issued),
                        issued_clips=len({r['clip'] for r in issued}),
                        error_clips=len({r['clip'] for r in issued if r[mode]!=r['label']}),
                        **{k:counts[k] for k in ('hit','wrong','false','hold')},
                        lost=sum(r['baseline']!='-' and r[mode]=='-' for r in group))
            for index,scope in enumerate(('test','history')):
                for target,sub in [('issues',issued),('hits',[r for r in issued if r[mode]==r['label']]),
                                   ('errors',[r for r in issued if r[mode]!=r['label']])]:
                    best = pack(sub,index)
                    item[scope+'_'+target] = len(best)
                    if split=='all':
                        for p,q,pair in best:
                            witness.append(dict(panel=p,mode=mode,scope=scope,target=target,clip=q,pair=pair,
                                             components=' '.join(sorted(resources[p,q,pair][index]))))
            summary.append(item)
write('summary',summary)
write('witness',witness)
