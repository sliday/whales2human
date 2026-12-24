"""Replay audiolink and force distinct reference assignments."""
import csv
from collections import defaultdict
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from statistics import mean
import sys
import numpy as np

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
sys.path.insert(0,str(here/'s07-join-audit'))
from common import read_pcm


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-audioassignment-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


meta = read(root/'id-audioindependence-components.csv',
            '9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')
features = read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')
dc = dict(enumerate(read(root/'S01/DominicaCodas.csv',
            '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'),2))
marks = defaultdict(list)
for r in read(root/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69'):
    marks[int(r['clip'])].append(int(r['local']))
paths = {i:root/f'S07/{i}.wav' for i in range(1,363)}
assert sha256(b''.join(sha256(p.read_bytes()).digest() for p in paths.values())).hexdigest()=='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3'
day,label,component,mixed,kind,n,dur,shape = ({} for _ in range(8))
for r,v in zip(meta,features,strict=True):
    i = int(r['clip'])
    s = dc[int(r['line'])]
    assert r['clip']==v['clip'] and r['label']==v['label']==s['IDN']
    day[i],label[i],component[i],mixed[i] = r['day'],r['label'],r['component'],int(r['mixed'])
    kind[i],n[i],dur[i] = s['CodaType'],int(s['nClicks']),Decimal(s['Duration'])
    gaps = np.array([float(s[f'ICI{j}']) for j in range(1,n[i])])
    assert min(gaps)>0 and dur[i]>0
    shape[i] = gaps/gaps.sum()
blocks = {i:i for i in day}
for r in read(root/'id-pcmfolds-edges.csv','2a9a0c14138c52f5b766816dad8da01102d04c45bfc88bea74ec0f5bfbd84aae'):
    a,b = (blocks[int(r[k])] for k in ('a','b'))
    blocks = {k:a if v==b else v for k,v in blocks.items()}
assert all((blocks[i]==blocks[j])==(component[i]==component[j]) for i in day for j in day)


def ratio(t):
    lengths = [dur[i] for i in t]
    return max(lengths)/min(lengths)


good = {i for i in day if len(marks[i])>=4 and min(np.diff(marks[i]))>=486}
original = read(Path(sys.argv[2]),'0577b6c6125720a7870f119520cc6578798a120e04d190298ebc6c2a0d6008fd')
triples = [tuple(int(r[k]) for k in ('query','same','rival')) for r in original]
assert len(set(triples))==2955
support = []
lags = np.arange(89,221)
bins = np.flatnonzero(np.diff(lags*10000//44100,prepend=-1))
profile,level = {},{}
for i in {i for t in triples for i in t}:
    x = read_pcm(str(paths[i]))[0][:,0].astype(float)
    curves,db = [],[]
    for m in marks[i]:
        v = x[m-88:m+353]
        assert len(v)==441
        c = np.correlate(v-v.mean(),v-v.mean(),'full')[440:]
        assert c[0]>0
        curves.append(abs(c[lags])/c[0])
        db.append(10*np.log10(c[0]/441))
    p = np.maximum.reduceat(np.mean(curves,axis=0),bins)
    v = next(r for r in features if int(r['clip'])==i)
    np.testing.assert_allclose(p,[float(v[f'x{k}']) for k in range(9,39)],atol=1e-12,rtol=0)
    profile[i],level[i] = p/np.linalg.norm(p),mean(db)


def credit(delta):
    return .5 if abs(delta)<=1e-12 else int(delta>0)


from itertools import combinations
from scipy.optimize import milp, Bounds, LinearConstraint

def record(step,group):
    support.append(dict(step=step,trials=len(group),queries=len({q for t in group for q in t[:-2]}),
                        days=len({day[t[0]] for t in group}),names=len({label[q] for t in group for q in t[:-2]})))


intervals = {int(r['clip']):[Decimal(dc[int(r['line'])][f'ICI{k}']) for k in range(1,n[int(r['clip'])])]
             for r in meta}
bad = set()
for i,j in combinations(day,2):
    if day[i]==day[j] and n[i]==n[j] and max(abs(x-y) for x,y in zip(intervals[i],intervals[j]))<Decimal('.002'):
        bad.update((i,j))
assert bad=={171,190}
metrics = ('profile','level','shape','duration')
def margins(q,a,b):
    return [profile[q]@(profile[a]-profile[b]), abs(level[q]-level[b])-abs(level[q]-level[a]),
            np.linalg.norm(shape[q]-shape[b])-np.linalg.norm(shape[q]-shape[a]),
            float(abs(dur[q]-dur[b])-abs(dur[q]-dur[a]))]


for t,r in zip(triples,original):
    assert [credit(z) for z in margins(*t)]==[float(r[k]) for k in metrics]
    assert set(t)<=good and ratio(t)<=Decimal('1.10')
    assert len({component[c] for c in t})==3 and len({(n[c],kind[c],len(marks[c])) for c in t})==1


def build(excluded,tag):
    clean = [t for t in triples if not excluded.intersection(t)]
    record(tag+'_screen',clean)
    look = defaultdict(list)
    for q,a,b in clean:
        look[day[q],a,b].append(q)
    pool = [(q,p,a,b) for q,a,b in clean if label[q]<label[b] for p in look[day[q],b,a]]
    record(tag+'_mutual',pool)
    pool = [t for t in pool if len({component[i] for i in t})==4]
    record(tag+'_four_components',pool)
    pool = sorted(t for t in pool if ratio(t)<=Decimal('1.10'))
    record(tag+'_four_durations',pool)
    return pool


def pack(pool):
    if not pool:
        return set()
    blocks = [{component[c] for c in t} for t in pool]
    matrix = np.array([[int(k in s) for s in blocks] for k in sorted(set.union(*blocks))])
    constraints = [LinearConstraint(matrix,0,1)]
    def solve(obj):
        fit = milp(-obj,integrality=1,bounds=Bounds(0,1),constraints=constraints,options={'mip_rel_gap':0})
        assert fit.success and fit.mip_gap==0
        return {pool[j] for j in np.flatnonzero(fit.x>.5)}
    ones = np.ones(len(pool))
    maximum = len(solve(ones))
    constraints.append(LinearConstraint(ones,maximum,maximum))
    selected = solve(np.random.default_rng(2535).random(len(pool)))
    assert len(selected)==maximum and len({component[c] for t in selected for c in t})==4*maximum
    return selected


def average(group,k,keys):
    if not group:
        return ''
    if not keys:
        return mean(r[k] for r in group)
    cells = defaultdict(list)
    for r in group:
        cells[r[keys[0]]].append(r)
    return mean(average(g,k,keys[1:]) for g in cells.values())


def analyze(tag,pool):
    selected = pack(pool)
    rows = []
    for t in pool:
        q,p,a,b = t
        assert day[a]==day[b]<day[q]==day[p] and label[q]==label[a]<label[b]==label[p]
        r = dict(screen=tag,q=q,p=p,a=a,b=b,dates=day[a]+' '+day[q],names=label[q]+' '+label[p],
                 blocks=' '.join(sorted(component[i] for i in t)),mixed=int(any(mixed[i] for i in t)),
                 close=int(max(abs(level[q]-level[p]),abs(level[a]-level[b]))<=3),
                 packed=int(t in selected))
        r['level_order'] = credit((level[q]-level[p])*(level[a]-level[b]))
        for k,x,y in zip(metrics,margins(q,a,b),margins(p,b,a)):
            r[k] = credit(x+y)
            assert abs((x+1.0)+(y-1.0)-(x+y))<1e-12
            r[k+'_tie'] = int(r[k]==.5)
            r[k+'_single'] = (credit(x)+credit(y))/2
            r[k+'_same'] = int({credit(x),credit(y)}=={0,1})
        rows.append(r)
    allrows.extend(rows)
    cuts = [('all','')]
    for key in ('dates','names'):
        for v in sorted({v for r in rows for v in r[key].split()}):
            cuts.extend([(key,v),('drop_'+key,v)])
    for panel in ('all','close','unmixed','packed'):
        group = [r for r in rows if panel=='all' or (not r['mixed'] if panel=='unmixed' else r[panel])]
        for cut,val in cuts:
            sub = [r for r in group if cut=='all' or (val in r[cut.removeprefix('drop_')].split())!=cut.startswith('drop_')]
            result = dict(screen=tag,panel=panel,cut=cut,value=val,quartets=len(sub),
                          clips=len({r[k] for r in sub for k in ('q','p','a','b')}),
                          components=len({v for r in sub for v in r['blocks'].split()}),
                          blocks=len({r['blocks'] for r in sub}),dates=len({r['dates'] for r in sub}),
                          cells=len({(r['dates'],r['names']) for r in sub}))
            for k in list(rows[0])[11:]:
                result[k] = average(sub,k,() if panel=='packed' else ('dates','names','blocks'))
            totals.append(result)


allrows,totals = [],[]
base = build(bad,'bank')
screen = read(Path(sys.argv[3]),'ceda78799c10096e0b46d2cd72505e86df4b8a5ae3fc52bf4485824325e4a427')
assert {int(r['clip']) for r in screen}==set(day)
excluded = {int(r['clip']) for r in screen if r['keep']=='0'}
assert bad<=excluded
strict = build(excluded,'strict')
print('exclusions',len(excluded),'identical',strict==base)
analyze('bank',base)
if strict!=base and strict:
    analyze('strict',strict)
write('support',support)
write('quartets',allrows)
write('summary',totals)
