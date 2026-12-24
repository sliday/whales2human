"""Rebuild consecutive windows with decimals and solve fits independently."""
import csv
import hashlib
from collections import defaultdict, Counter
from datetime import datetime
from decimal import Decimal as D
from math import log, fsum
from pathlib import Path
from statistics import median
import sys
import numpy as np

root,out = map(Path,sys.argv[1:])
base = Path(__file__).resolve().parents[1]

# Verify independently before parsing any input or reading predictions.
for path, expected in (
    (root/'roles.csv', '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'),
    (root/'dialogues.csv', '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'),
    (base/'galapagos-ocean/extensions/dominica/retag_context.csv',
     'dbd6385981db117d575a95a392780383fd48b57b8f88bed53fe865ec57a45eda'),
):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != expected:
        raise ValueError(f"SHA-256 mismatch for {path.name}: {digest}")
    print("verified SHA-256", path.name, digest)


def read(path):
    with path.open(encoding='utf-8-sig') as stream:
        return list(csv.DictReader(stream))

answers = {}
for line in out.read_text().splitlines():
    f = line.split()
    if f[0] in ('case','uncapped'):
        key = f[0],f[1],f[2],int(f[3])
        assert key not in answers
        answers[key] = list(map(float,f[4:]))

ctx = read(base/'galapagos-ocean/extensions/dominica/retag_context.csv')
seq = defaultdict(list)
valid = {}
for i,r in enumerate(read(root/'roles.csv'),2):
    if int(r['Whale'])!=1:
        continue
    s = D(r['TsTo'])
    seq[r['Tag']].append((s,i))
    d = ctx[i-2]
    assert int(d['row'])==i and d['tag']==r['Tag']
    u,w,k = r['Unit'],r['IDN'],r['guy_coda_type']
    if (r['Focal'][:1]!='1' or d['motion']!='ok' or d['dual_credit']!='0' or not d['depth_m']
            or not w.isdigit() or len(w)!=4 or w in ('0000','9999') or len(u)!=1
            or not u.isalpha() or not k or 'NOISE' in k):
        continue
    n = int(r['nClicks'])
    if not 3<=n<=41:
        continue
    gaps = [D(r['ICI'+str(j)]) for j in range(1,n)]
    if min(gaps)<=0:
        continue
    day = datetime.strptime(r['Date'].replace('מרץ','03').replace('מאי','05'),'%d-%m-%Y').date()
    tail = log(sum(gaps[-2:])*(n-3)/(2*sum(gaps[:-2]))) if n>=5 else None
    valid[i] = ((w,k,n),s+sum(gaps),log(sum(gaps)/(n-1)),day,
                int(D(d['depth_m'])>=20)+int(D(d['depth_m'])>=40),tail)

panels = defaultdict(list)
for tag,items in seq.items():
    items.sort()
    counts = Counter()
    for j in range(1,len(items)):
        s,i = items[j]
        u,h = items[j-1]
        if i not in valid or h not in valid:
            continue
        key,_,y,day,_,_ = valid[i]
        old,end,p,_,band,tail = valid[h]
        if old!=key or s<=end:
            continue
        pause = s-end
        def offer(test,inputs,target):
            bucket = sum(pause>=v for v in (5,15,60,300)) if test=='reset' else 0
            counts[test,bucket]+=1
            data = (day,i,h,float(pause),target,inputs)
            panels['uncapped',test].append(data)
            if counts[test,bucket]<=(10 if test=='reset' else 20):
                panels['case',test].append(data)
        past = [valid[a] for t,a in items if a in valid and valid[a][0]==key and valid[a][1]<u]
        if len(past)>=2:
            m = median(v[2] for v in past)
            ts = [2,5,10,20,30,60,120,300,600,1800,3600]
            choices = [m+(p-m)*v/4 for v in range(5)]
            choices.extend([p if pause<t else m for t in ts])
            choices.extend([m+(p-m)*pow(.5,float(pause)/t) for t in ts])
            offer('reset',choices,y)
            if tail is not None:
                _,kind,n = key
                z = [p,p-m,abs(m-p),n,band,int(kind=='1+1+3'),int(kind=='5R1'),
                     tail,abs(tail-median(v[-1] for v in past))]
                offer('jump',z,int(abs(y-p)>=log(1.15)))
        if j>=5:
            hist = items[j-5:j]
            if all(a in valid and valid[a][0]==key and valid[a][1]<items[j-4+idx][0]
                   for idx,(_,a) in enumerate(hist)):
                x = [valid[a][2] for t,a in hist]
                offer('memory',[fsum(x[-k:])/k for k in range(1,6)]+
                      [sum(v*2**k for k,v in enumerate(x))/31],y)

for (label,test),rows in panels.items():
    for day in sorted({r[0] for r in rows}):
        train = [r for r in rows if abs((day-r[0]).days)>1]
        lookup = Counter(r[0] for r in train)
        w = np.array([1/lookup[r[0]] for r in train])
        cases = [r for r in rows if r[0]==day]
        x = np.array([r[-1] for r in train])
        y = np.array([r[-2] for r in train])
        q = np.array([r[-1] for r in cases])
        if test=='jump':
            # Explicit intercept with penalty rows. No normal equations.
            mu = w@x/sum(w)
            sd = np.sqrt(w@((x-mu)**2)/sum(w))
            sd[sd<1e-12] = 1
            cols = [np.full(len(q),w@y/sum(w))]
            for n in [7,9]:
                design = np.column_stack([np.ones(len(x)),((x-mu)/sd)[:,:n]])
                penalty = np.eye(n+1)[1:]*np.sqrt(.5)
                a = np.vstack([design*np.sqrt(w[:,None]),penalty])
                coef = np.linalg.lstsq(a,np.r_[y*np.sqrt(w),np.zeros(n)],rcond=None)[0]
                cols.append(np.clip(coef[0]+((q-mu)/sd)[:,:n]@coef[1:],0,1))
            estimates = np.column_stack(cols)
        else:
            loss = w@np.abs(x-y[:,None])
            best = np.argmin(loss[:5])
            ids = [0,1,2,3,4,5,best] if test=='memory' else [
                4,0,best,5+np.argmin(loss[5:16]),16+np.argmin(loss[16:])]
            estimates = q[:,ids]
        for (_,i,h,g,t,_),pred in zip(cases,estimates):
            key = label,test,day.isoformat(),i
            np.testing.assert_allclose(answers.pop(key),[h,g,t,*pred],atol=1e-8,rtol=0,err_msg=str(key))
    print('verified',label,test,len(rows))
assert not answers

# Independent check of the post-score within-record comparison.
sections = defaultdict(set)
for r in read(root/'dialogues.csv'):
    if r['REC'].startswith('sw061b'):
        sections[D(r['TsTo'])].add(r['REC'][6:9])
raw = read(root/'roles.csv')
def record(i):
    r = raw[i-2]
    if r['REC']=='sw061b00':
        part, = sections[D(r['TsTo'])]
        return r['REC']+'_'+part
    return r['REC']

groups = defaultdict(lambda:defaultdict(list))
for d,i,h,g,y,inputs in panels['case','reset']:
    if g>=15 or record(i)!=record(h) or valid[i][4]!=valid[h][4]:
        continue
    key = d,record(i),valid[i][4],valid[i][0]
    groups[key][g>=5].append(abs(valid[i][2]-valid[h][2]))
byday = defaultdict(list)
for key,v in groups.items():
    if len(v)==2:
        byday[key[0]].append([np.mean(v[x]) for x in (False,True)])
means = np.array([np.mean(x,axis=0) for x in byday.values()])
print('same-context cells',sum(map(len,byday.values())),len(means),means.mean(0),
      sum(means[:,0]<means[:,1]))

triples = {}
for line in out.read_text().splitlines():
    if line.startswith('triple '):
        _,a,b,c,order,x,y = line.split()
        triples[int(a),int(b),int(c)] = order,float(x),float(y)
uncapped = {i for d,i,*_ in panels['uncapped','reset']}
n = 0
separate = defaultdict(lambda:defaultdict(list))
for tag,items in seq.items():
    free = 0
    for j in range(len(items)-2):
        (_,a),(u,b),(v,c) = items[j:j+3]
        if not {b,c}<=uncapped or len({(record(i),valid[i][4]) for i in (a,b,c)})!=1:
            continue
        g,h = u-valid[a][1],v-valid[b][1]
        if not min(g,h)<5<=max(g,h)<15:
            continue
        order,x,y = triples.pop((a,b,c))
        scores = [abs(valid[b][2]-valid[i][2]) for i in (a,c)]
        if h<g:
            scores.reverse()
        assert (order=='short-first')==(g<h) and np.allclose(scores,[x,y])
        n+=1
        if j>=free:
            separate[valid[c][3]][tag,record(c),valid[c][4],valid[c][0]].append(scores)
            free = j+3
assert not triples
final = np.array([np.mean([np.mean(v,axis=0) for v in d.values()],axis=0) for d in separate.values()])
print('triples',n,'disjoint',sum(len(v) for d in separate.values() for v in d.values()),
      len(final),final.mean(0),sum(final[:,0]<final[:,1]))
