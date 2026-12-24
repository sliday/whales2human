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

sections = defaultdict(set)
for r in read(root/'dialogues.csv'):
    if r['REC'].startswith('sw061b'):
        sections[D(r['TsTo'])].add(r['REC'][6:9])
block,ts = {},{}
marks = defaultdict(list)
for i,r in enumerate(read(root/'roles.csv'),2):
    rec = r['REC']
    ts[i] = D(r['TsTo'])
    if rec=='sw061b00':
        part, = sections[ts[i]]
        rec += '_'+part
    block[i] = rec
    marks[rec].append((ts[i],i,int(r['Whale'])))

lines = [x.split() for x in out.read_text().splitlines() if x.split()]
gaps = {(int(x[2]),int(x[3])):float(x[4]) for x in lines if x[0]=='gap'}
chains = {x[2]:(int(x[1]),list(map(float,x[3:]))) for x in lines if x[0]=='chain'}
anchors = {int(x[1]):x[2:] for x in lines if x[0]=='anchor'}
preds = {int(x[1]):list(map(float,x[2:])) for x in lines if x[0]=='pred'}
print('expected',len(gaps),len(chains),len(anchors))
data = []
depth = defaultdict(list)
complete = 0
for tag,items in seq.items():
    ids = [h for t,h in sorted(items)]
    delta = [None]
    for a,b in zip(ids,ids[1:]):
        d = None
        if (a in valid and b in valid and block[a]==block[b]
                and valid[a][0][0]==valid[b][0][0] and valid[a][1]<ts[b]):
            d = ts[b]-valid[a][1]
            assert abs(float(d)-gaps.pop((a,b)))<1e-8
            depth[valid[b][3]].append(log(d))
        delta.append(d)
    delta.append(None)
    perrec = Counter()
    nt = 0
    for j,i in enumerate(ids):
        if i not in valid:
            continue
        k = j
        while delta[k] is not None and delta[k]<5:
            k-=1
        run = ids[k:j+1]
        if len(run)>=3 and (delta[j+1] is None or delta[j+1]>=5):
            ok,values = chains.pop(','.join(map(str,run)))
            assert ok==int(delta[k] is not None and delta[j+1] is not None)
            complete+=ok
            obs = [[valid[q][2],valid[q][0][2]] for q in run]
            np.testing.assert_allclose(values,obs[0]+list(np.mean(obs[1:-1],axis=0))+obs[-1])
        if k==j:
            continue
        rec = block[i]
        (_,typ,n),t,pace,d,*_ = valid[i]
        visible = sorted((s,h,a) for s,h,a in marks[rec] if t-15<=s<=t)
        recent = [s for s,h,a in visible if a==2]
        if not recent or any(a==1 and (s,h)>(ts[i],i) and s<=t for s,h,a in marks[rec]):
            continue
        if max(marks[rec])[0]<t+3 or perrec[rec]>=12 or nt>=40:
            continue
        perrec[rec]+=1
        nt+=1
        future = [(s,a) for s,h,a in marks[rec] if a<=2 and t<s<=t+3]
        y = int(bool(future) and min(future)[1]==2)
        age = t-recent[-1]
        period = recent[-1]-recent[-2] if len(recent)>1 else D(15)
        earlier = [valid[q] for q in run[:-1]]
        x = list(map(float,[pace,n,log(t-ts[i]),typ=='1+1+3',typ=='5R1',age,age*age,
              len(recent),period,abs(period-age),delta[j],sum(a==1 for s,h,a in visible),
              log(len(run)),log(t-ts[run[0]]),np.mean([v[2] for v in earlier]),
              np.mean([v[0][2] for v in earlier]),sum(delta[k+1:j+1])/(j-k),
              np.mean([v[0][1]==typ for v in earlier])]))
        date_s,target,history,*features = anchors.pop(i)
        assert date_s==str(d) and int(target)==y and list(map(int,history.split(',')))==run
        np.testing.assert_allclose(x,list(map(float,features)),atol=1e-8,rtol=0)
        data.append((i,d,y,x))
assert not gaps and not chains and not anchors
print('bounded runs',complete,'events',sum(r[2] for r in data))
grid = np.linspace(-4,6,1001)
peaks = np.mean([np.mean(np.exp(-((grid[:,None]-v)**2)/.18),axis=1)
                 for v in depth.values()],axis=0)
print('peaks', [np.exp(grid[j]) for j in range(1,1000)
                if peaks[j]>max(peaks[j-1],peaks[j+1],.2*max(peaks))])
errors = []
for day in sorted({d for i,d,y,x in data}):
    train = [r for r in data if abs((day-r[1]).days)>1]
    test = [r for r in data if r[1]==day]
    counts = Counter(d for i,d,y,x in train)
    weights = np.array([1/counts[d] for i,d,y,x in train])
    y = np.array([r[2] for r in train])
    x = np.array([r[3] for r in train])
    q = np.array([r[3] for r in test])
    mu = weights@x/weights.sum()
    sd = np.sqrt(weights@((x-mu)**2)/weights.sum())
    sd[sd<1e-12] = 1
    estimates = []
    for cols in [[],[*range(5)],[*range(5),*range(12,18)],[*range(12)],[*range(18)],[*range(5,10)]]:
        z = np.column_stack([np.ones(len(train)),((x-mu)/sd)[:,cols]])
        penalty = np.eye(len(cols)+1)[1:]*np.sqrt(.5)
        coef = np.linalg.lstsq(np.vstack([z*np.sqrt(weights[:,None]),penalty]),
                               np.r_[y*np.sqrt(weights),np.zeros(len(cols))],rcond=None)[0]
        estimates.append(np.clip(coef[0]+((q-mu)/sd)[:,cols]@coef[1:],0,1))
    estimates = np.array(estimates).T
    for r,p in zip(test,estimates):
        np.testing.assert_allclose(preds.pop(r[0]),p[:5],atol=1e-8,rtol=0)
    errors.append(np.mean((estimates-np.array([r[2] for r in test])[:,None])**2,axis=0))
assert not preds
print('checked Brier',np.mean(errors,axis=0))

# Independent forward fit using an augmented least-squares system.
training = [r for r in data if r[1].isoformat()<='2015-03-31']
later = [r for r in data if r[1].isoformat()>='2015-04-02']
ids = {valid[r[0]][0][0] for r in training}
weights = np.array([1/sum(z[1]==r[1] for z in training) for r in training])
x = np.array([r[3] for r in training])
mu = np.average(x,axis=0,weights=weights)
sd = np.sqrt(np.average((x-mu)**2,axis=0,weights=weights))
sd[sd<1e-12]=1
y = np.array([r[2] for r in training])
for unseen in (False,True):
    eligible = [r for r in later if not unseen or valid[r[0]][0][0] not in ids]
    losses = defaultdict(list)
    for cols in [range(5),range(5,10),range(12),range(18)]:
        a = np.column_stack([np.ones(len(x)),((x-mu)/sd)[:,cols]])
        reg = np.eye(a.shape[1])[1:]*np.sqrt(.5)
        b = np.linalg.lstsq(np.vstack([a*np.sqrt(weights[:,None]),reg]),
                            np.r_[y*np.sqrt(weights),np.zeros(len(cols))],rcond=None)[0]
        byday = defaultdict(list)
        for i,d,outcome,v in eligible:
            pred = np.clip(b[0]+((v-mu)/sd)[cols]@b[1:],0,1)
            byday[d].append((pred-outcome)**2)
        for d,v in byday.items():
            losses[d].append(np.mean(v))
    print('forward',len(eligible),len(losses),np.mean(list(losses.values()),axis=0))
