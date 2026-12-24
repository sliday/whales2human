"""Relative rank controls, matched horizons and context ablations."""
from collections import Counter, defaultdict
from datetime import date, datetime
from fractions import Fraction as Q
from itertools import combinations, permutations
from math import log, dist
from pathlib import Path
from random import Random
from runpy import run_path
from statistics import median, fmean
from typing import NamedTuple
import csv
import hashlib
import sys
import numpy as np

root = Path(sys.argv[1])
exp = Path(__file__).resolve().parents[1]
_,old,_ = run_path(str(exp/'caller-by-type/run.py'))['read'](root/'DominicaCodas.csv')
cells = defaultdict(lambda:defaultdict(list))
for (kind,n),calls in old.items():
    for c in calls:
        cells[c.day,c.unit,kind,n][c.name].append(round(1e7*fmean(c.gaps)))
trios = {key:{i:g[i] for i in sorted(g) if len(g[i])>=2}
         for key,g in sorted(cells.items()) if sum(len(x)>=2 for x in g.values())>=3}


def split(group,mode):
    odd,even = {},{}
    for i,orig in group.items():
        x = orig.copy()
        if mode=='random':
            rng.shuffle(x)
        a,b = (x[:len(x)//2],x[len(x)//2:]) if mode=='half' else (x[::2],x[1::2])
        odd[i],even[i] = median(a),median(b)
    return odd,even


def score(a,b,detail=None):
    rows = []
    for triple in combinations(a,3):
        i,j,k = sorted(triple,key=a.get)
        if not a[i]<a[j]<a[k]:
            continue
        x,y,z = b[i],b[j],b[k]
        def win(p,q):
            return int(p<q)+.5*int(p==q)
        first,mid,last = int(x<min(y,z)),int(min(x,z)<y<max(x,z)),int(z>max(x,y))
        s = (win(x,z),first,mid,last,(first+last)/2-mid,(win(x,y)+win(y,z))/2)
        if detail:
            print('trio',*detail,i,j,k,*s)
        rows.append(s)
    return rows


def average(rows):
    return list(map(fmean,zip(*rows)))


def rank(mode,detail=False):
    days = defaultdict(list)
    for key,g in trios.items():
        days[key[0]].extend(score(*split(g,mode),key if detail else None))
    rows = [x for v in days.values() for x in v]
    daymeans = [average(v) for v in days.values() if v]
    if detail:
        print(mode,len(rows),len(daymeans),list(map(sum,zip(*rows))),average(daymeans))
        print('omit',mode,[average(daymeans[:i]+daymeans[i+1:])[4] for i in range(len(daymeans))])
    return average(daymeans),days


observed,days = rank('odd',True)
rank('half',True)
# Convolution keeps all assignments for one cell together.
for idx in (0,4):
    distribution = Counter({Q(0):1})
    for key,g in trios.items():
        a,b = split(g,'odd')
        if not score(a,b):
            continue
        counts = Counter()
        for order in permutations(b.values()):
            s = score(a,dict(zip(b,order)))
            counts[sum(Q(row[idx]) for row in s)/len(days[key[0]])]+=1
        new = Counter()
        for u,m in distribution.items():
            for v,n in counts.items():
                new[u+v]+=m*n
        distribution = new
    total = sum(distribution.values())
    tail = sum(n for v,n in distribution.items() if float(v)/len(days)>=observed[idx]-1e-12)
    print('exact',idx,total,tail,tail/total)
rng = Random(1724)
splits = [rank('random') for _ in range(999)]
sims = np.array([m for m,d in splits])
print('reshuffle',sims.mean(0),np.quantile(sims,[.025,.975],axis=0),
      (sims[:,0]==1).sum(),(sims[:,4]>=observed[4]-1e-12).sum())
print('full-perfect',Counter((sum(map(len,d.values())),m[0]==1) for m,d in splits))


class Record(NamedTuple):
    row:int
    day:str
    unit:str
    name:str
    kind:str
    gaps:tuple
    tag:str=''
    start:float=0
    depth:int=-1


def table(path):
    with path.open(encoding='utf-8-sig') as stream:
        return list(csv.DictReader(stream))


depthfile = exp/'galapagos-ocean/extensions/dominica/retag_context.csv'
assert hashlib.sha256(depthfile.read_bytes()).hexdigest()=='dbd6385981db117d575a95a392780383fd48b57b8f88bed53fe865ec57a45eda'
assert hashlib.sha256((root/'roles.csv').read_bytes()).hexdigest()=='17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
depths = {int(x['row']):x for x in table(depthfile)}
dates = {'sw'+v[5:]:r['date'] for r in table(exp.parent/'tools/encounters.csv')
         for v in r['views'].split() if v.startswith('S19A:')}
wear = []
for i,r in enumerate(table(root/'roles.csv'),2):
    d = depths[i]
    tag = r['Tag']
    assert d['tag']==tag
    if (not r['Focal'].startswith('1') or r['Whale']!='1' or d['motion']!='ok'
            or d['dual_credit']!='0' or not d['depth_m']):
        continue
    unit,name,kind,n = r['Unit'],r['IDN'],r['guy_coda_type'],int(r['nClicks'])
    if not (len(unit)==1 and unit.isalpha() and len(name)==4 and name.isdigit()
            and 0<int(name)<9999 and kind and 'NOISE' not in kind and 3<=n<=41):
        continue
    g = tuple(float(r[f'ICI{j}']) for j in range(1,n))
    m = float(d['depth_m'])
    if min(g)>0:
        wear.append(Record(i,dates[tag],unit,name,kind,g,tag,float(r['TsTo']),int(m>=20)+int(m>=40)))
print('wear',len(wear),len({x.day for x in wear}),len({x.name for x in wear}))


def report(key,rows):
    group = defaultdict(list)
    for d,*v in rows:
        group[d].append(v)
    means = [average(g) for g in group.values()]
    print('result',key,len(rows),len(group),average(means))
    if len(means)>1 and len(means[0])==2:
        delta = [v[1]-v[0] for v in means]
        omit = [fmean(delta[:i]+delta[i+1:]) for i in range(len(delta))]
        print('delete',key,min(omit),max(omit))


comparisons = []
def compare_clock(groups,limits,kind):
    counts = Counter()
    matched = defaultdict(list)
    for key,values in sorted(groups.items()):
        seq = sorted(values)
        for i,(t,row,end,z,day) in enumerate(seq):
            prev = {}
            for s,r,e,w,_ in seq[:i]:
                lag = t-s
                if e>=t or lag<(2 if kind=='days' else 0):
                    continue
                j = sum(lag>=v for v in limits)
                prev[j]=(r,abs(log(z/w)))
            counts.update(prev.keys())
            if 0 not in prev:
                continue
            for j in sorted(prev.keys()-{0}):
                matched[j].append((day,prev[0][1],prev[j][1]))
                comparisons.append((kind,j,day,row,prev[0][0],prev[j][0],*matched[j][-1][1:]))
                print('clock',kind,j,day,row,prev[0][0],prev[j][0],*matched[j][-1][1:])
    print('support',kind,counts)
    for j,rows in matched.items():
        report(kind+str(j),rows)


daily = defaultdict(list)
for (day,unit,kind,n),g in cells.items():
    t = date.fromisoformat(day).toordinal()
    for i,vals in g.items():
        daily[unit,kind,n,i].append((t,day+'_'+unit+'_'+kind+'_'+str(n)+'_'+i,t,median(vals),day))
compare_clock(daily,[31,366],'days')

counts,caps = Counter(),Counter()
matched = defaultdict(list)
prior = defaultdict(list)
for x in sorted(wear,key=lambda x:(x.tag,x.start,x.row)):
    key = x.tag,x.name,x.kind,len(x.gaps)
    bins = {}
    for y in prior[key]:
        lag = x.start-y.start
        if lag>sum(y.gaps):
            j = sum(lag>=v for v in [60,600,3600])
            bins[j] = y
    prior[key].append(x)
    counts.update(bins.keys())
    if 0 not in bins:
        continue
    for j in sorted(bins.keys()-{0}):
        if caps[x.tag,j]>=10:
            continue
        caps[x.tag,j]+=1
        scores = [abs(log(sum(x.gaps)/sum(bins[k].gaps))) for k in (0,j)]
        matched[j].append((x.day,*scores))
        comparisons.append(("seconds",j,x.day,x.row,bins[0].row,bins[j].row,*scores))
        print('clock','seconds',j,x.day,x.row,bins[0].row,bins[j].row,*scores)
print('support','seconds',counts)
for j,rows in matched.items():
    report('seconds'+str(j),rows)


def identify(q,training):
    byname = defaultdict(lambda:defaultdict(list))
    for r in training:
        byname[r.name][r.day].append(tuple(map(log,r.gaps)))
    target = tuple(map(log,q.gaps))
    distances = {i:dist(target,average([average(v) for v in g.values()])) for i,g in byname.items()}
    winners = [i for i,d in distances.items() if d-min(distances.values())<=1e-12]
    return int(q.name in winners)/len(winners),1/len(distances)


catalog = [Record(c.line,c.day,c.unit,c.name,k,c.gaps) for (k,n),g in old.items() for c in g]
joint, multiple = [], []
for label,source in [('catalog',catalog),('depth',wear)]:
    outcomes = []
    for q in source:
        if label=='catalog':
            count = [x for x in source if x.day!=q.day and len(x.gaps)==len(q.gaps)]
            typ = [x for x in count if x.kind==q.kind]
            unit = [x for x in typ if x.unit==q.unit]
            names = {x.name for x in unit}
            if q.name not in names or len(names)<2:
                continue
            present = {x.name for x in source if x.day==q.day and x.unit==q.unit}
            choices = [count,typ,unit,[x for x in unit if x.name in present]]
        else:
            typ = [x for x in source if x.kind==q.kind and len(x.gaps)==len(q.gaps)
                   and abs((date.fromisoformat(q.day)-date.fromisoformat(x.day)).days)>1]
            same = [x for x in typ if x.depth==q.depth]
            names = {x.name for x in same}
            if q.name not in names or len(names)<2:
                continue
            choices = [[x for x in typ if x.name in names],same]
        result = [identify(q,g) for g in choices]
        extra = int(result[-1][1]==1) if label=='catalog' else int(len({x.name for x in same if x.unit==q.unit})>1)
        if label=="depth" and extra:
            joint.append((q.day,*(identify(q,[v for v in g if v.unit==q.unit])[0] for g in choices)))
        if label=="catalog" and not extra:
            multiple.append((q.day,result[2][0]-result[2][1],result[3][0]-result[3][1]))
        scores = [v for pair in result for v in pair]+[extra]
        print('id',label,q.row,q.day,*scores)
        outcomes.append((q.day,*scores))
    report(label,outcomes)
    print('totals',label,[sum(v) for v in zip(*(s for d,*s in outcomes))])
    for j in range(2,len(outcomes[0])-2,2) if outcomes else []:
        baseline = 0 if j==2 else 2
        report(label+str(j),[(d,s[baseline]-s[baseline+1],s[j]-s[j+1]) for d,*s in outcomes])

report('joint',joint)
report('multiple',multiple)
audit = run_path(str(exp/'half-second/sections.py'))
meta = audit['rows'](root/'roles.csv','17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
original = audit['rows'](root/'dialogues.csv','1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2')
sections = audit['crosswalk'](meta,original)
byrow = {v.row:v for v in wear}
sizes = {'_'.join((d,u,k,str(n),i)):len(v) for (d,u,k,n),g in cells.items() for i,v in g.items()}
seen = set()
sensitivity = defaultdict(list)
for kind,j,d,i,r,s,a,b in comparisons:
    key = kind+str(j)
    line = d,a,b
    sensitivity[key,'all'].append(line)
    if kind=='seconds':
        tag = byrow[i].tag
        if (tag,j) not in seen:
            sensitivity[key,'first'].append(line)
            seen.add((tag,j))
        if len({byrow[x].depth for x in (i,r,s)})==1:
            sensitivity[key,'band'].append(line)
            if len({(meta[x]['REC'],sections.get(x)) for x in (i,r,s)})==1:
                sensitivity[key,'block'].append(line)
    elif sizes[r]==sizes[s]:
        sensitivity[key,'equal'].append(line)
reference = defaultdict(list)
for (d,u,k,n),group in sorted(cells.items()):
    for whale,z in group.items():
        targets = {}
        for prev,people in reference[u,k,n]:
            delta = (date.fromisoformat(d)-date.fromisoformat(prev)).days
            if delta<2 or whale not in people or len(people)<2:
                continue
            j = 0 if delta<=30 else 1 if delta<=365 else 2
            targets[j] = (prev,people[whale],median(x for i,x in people.items() if i!=whale))
        for j,(prev,own,other) in targets.items():
            a,b = abs(log(median(z)/own)),abs(log(median(z)/other))
            print('identity',d,u,k,n,whale,prev,j,a,b)
            sensitivity['identity'+str(j),'matched'].append((d,a,b))
            for h in (1,2):
                if h in targets and 0 in targets and j in (0,h):
                    sensitivity['identity'+str(j),'both'+str(h)].append((d,a,b))
    reference[u,k,n].append((d,{i:median(g) for i,g in group.items()}))

for (key,mode),rows in sorted(sensitivity.items()):
    gains = defaultdict(list)
    wins = 0
    for d,a,b in rows:
        gains[d].append(b-a)
        wins += int(a<b)+.5*int(a==b)
    v = list(map(fmean,gains.values()))
    # Same two-sided date sign comparison, vectorized for larger date counts.
    sums = np.array([0.])
    for x in v:
        sums = np.concatenate((sums+x,sums-x))
    tail = int(sum(np.abs(sums)>=abs(sum(v))-1e-12))
    if key.startswith('identity'):
        report(key+mode,rows)
    print('stress',key,mode,len(rows),len(v),wins,fmean(v),tail,2**len(v))
