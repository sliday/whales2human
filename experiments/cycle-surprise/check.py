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
    valid[i] = ((w,k,n),s+sum(gaps),log(sum(gaps)/(n-1)),day,
                int(D(d['depth_m'])>=20)+int(D(d['depth_m'])>=40))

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
    block[i] = (r["Tag"],rec)
    marks[block[i]].append((ts[i],i,int(r['Whale'])))

lines = [x.split() for x in out.read_text().splitlines() if x.split()]
cases = {(x[1],int(x[2])):x[3:] for x in lines if x[0]=='case'}
profiles = {(x[1],x[2],x[3]):list(map(float,x[4:])) for x in lines if x[0]=='id'}
samples = defaultdict(list)
windows = defaultdict(list)
for tag,events in sorted(seq.items()):
    chain = []
    for s,i in sorted(events):
        if i not in valid:
            chain.clear()
            continue
        if chain:
            j = chain[-1]
            if (block[j]!=block[i] or valid[j][0][0]!=valid[i][0][0]
                    or s<=valid[j][1] or s-ts[j]>15):
                chain.clear()
        chain.append(i)
        if len(chain)>=2:
            j = chain[-2]
            w,k,n = valid[j][0]
            samples[valid[j][3],w,k].append(log(s-ts[j]))
        for size in [4,5]:
            if len(chain)<size:
                continue
            a,b,c,d = chain[-size:][:4]
            m = marks[block[d]]
            end = valid[d][1]
            if size==4:
                if any(t>end+8 for t,_,_ in m):
                    windows['gap'].append((d,int(all(t<=end or t>end+8 for t,_,_ in m))))
            else:
                windows['type'].append((d,int(valid[d][0][1]!=valid[i][0][1])))
                windows['depth'].append((d,int(abs(D(ctx[i-2]['depth_m'])-D(ctx[d-2]['depth_m']))>=5)))
                if end<=ts[d]+2<s:
                    windows['return'].append((d,log(s-ts[d])))
assert len(cases)==sum(map(len,windows.values()))
for task,data in windows.items():
    days,features,y,pred = [],[],[],[]
    for i,target in data:
        x = cases[task,i]
        assert str(valid[i][3])==x[0] and abs(target-float(x[1]))<1e-9
        days.append(valid[i][3])
        y.append(target)
        pred.append(list(map(float,x[2:4])))
        features.append(list(map(float,x[8 if task=='return' else 7:])))
    X,Y = np.array(features),np.array(y)
    losses = []
    for dt in sorted(set(days)):
        test = np.array([d==dt for d in days])
        train = np.array([abs((d-dt).days)>1 for d in days])
        weights = np.array([1/days.count(d) for d in days])[train]
        for col,h in enumerate([X[:,:-2 if task=='return' else -1],X]):
            mu = np.average(h[train],axis=0,weights=weights)
            sd = np.average((h[train]-mu)**2,axis=0,weights=weights)**.5
            sd[sd<1e-10] = 1
            z = np.column_stack([np.ones(len(Y)),(h-mu)/sd])
            A = np.vstack([z[train]*np.sqrt(weights[:,None]),np.eye(z.shape[1])[1:]*.5**.5])
            B = np.r_[Y[train]*np.sqrt(weights),np.zeros(h.shape[1])]
            p = z[test]@np.linalg.lstsq(A,B,rcond=None)[0]
            if task!='return':
                p = p.clip(0,1)
            np.testing.assert_allclose(p,np.array(pred)[test,col],atol=1e-9,rtol=0)
        losses.append(((np.array(pred)[test]-Y[test,None])**2).mean(0))
    print(task,len(data),len(losses),np.mean(losses,axis=0))
for omit in [None,'5151']:
    scores = defaultdict(list)
    for (dt,w,k),v in samples.items():
        if len(v)<3 or w==omit:
            continue
        groups = defaultdict(list)
        for (day,u,kind),p in samples.items():
            if len(p)>=3 and kind==k and abs((dt-day).days)>1 and u!=omit:
                groups[u==w].append(median(p))
        if len(groups)==2:
            y,b,a = median(v),median(groups[False]),median(groups[True])
            if not omit:
                np.testing.assert_allclose(profiles.pop((str(dt),w,k)),[y,b,a],atol=1e-9,rtol=0)
            scores[dt].append([abs(b-y),abs(a-y)])
    print('omit',omit,sum(map(len,scores.values())),np.mean([np.mean(v,0) for v in scores.values()],0))
assert not profiles
