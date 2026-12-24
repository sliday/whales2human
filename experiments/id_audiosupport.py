"""Compare rank statistics on fixed #2130 chronological winners."""
from collections import defaultdict, Counter
from itertools import product
from pathlib import Path
from statistics import mean
import csv
import sys
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import id_blockreject as br

def write(label,rows):
    with (here/f'id-audiosupport-{label}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)

features,x = br.inputs(Path(sys.argv[1]))
meta = br.read(Path(sys.argv[2]),'9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')
import warnings
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

prior = br.read(Path(sys.argv[3]),'88576c35bba89352c899990ac2eefaa86e20045cc1e969400dfdaf9570dcced5')
ref = {(r['arm'],r['method'],r['omit'],r['clip']):r for r in prior if r['method'] in ('full','profile')}
assert len(ref)==1084
assert all(r['clip']==v['clip'] for r,v in zip(meta,features,strict=True))
day = np.array([r['day'] for r in meta])
label = np.array([r['label'] for r in meta])
block = np.array([r['component'] for r in meta])
scores,folds = [],[]
metrics = ('prob','logit','near')
for d in br.dates:
    test = np.flatnonzero(day==d)
    if not any(day<d):
        continue
    for omit,arm,method in product(sorted(set(label[test])),('raw','purge'),('full','profile')):
        train = (day<d)&(label!=omit)
        if arm=='purge':
            train &= ~np.isin(block,block[(day<d)&(label==omit)])
        assert len(set(label[train]))>=3
        data = x if method=='full' else x[:,10:]
        scaler = StandardScaler().fit(data[train])
        a,b = scaler.transform(data[train]),scaler.transform(data[test])
        model = LogisticRegression(solver='liblinear',multi_class='ovr',class_weight='balanced',
                                   C=1,random_state=1,max_iter=500,tol=.0001)
        with warnings.catch_warnings():
            warnings.simplefilter('ignore',FutureWarning)
            model.fit(a,label[train])
        logits = model.decision_function(b)
        probabilities = model.predict_proba(b)
        sig = 1/(1+np.exp(-logits))
        assert np.allclose(sig/sig.sum(axis=1,keepdims=True),probabilities,rtol=0,atol=1e-12)
        batch = []
        for j,i in enumerate(test):
            v = ref[arm,method,omit,meta[i]['clip']]
            k = probabilities[j].argmax()
            w = model.classes_[k]
            assert w==v['winner'] and k==logits[j].argmax()
            assert abs(probabilities[j,k]-float(v['score']))<1e-10
            gallery = np.flatnonzero(train&(label==w))
            distances = np.linalg.norm(scaler.transform(data[gallery])-b[j],axis=1)
            r = dict(day=d,omit=omit,clip=v['clip'],label=v['label'],arm=arm,method=method,
                     winner=w,known=int(v['role']=='known'),correct=int(w==v['label']),
                     prob=float(probabilities[j,k]),logit=float(logits[j,k]),
                     near=-float(distances.min()),nearest=meta[gallery[distances.argmin()]]['clip'])
            scores.append(r)
            batch.append(r)
        for target in ('known','correct'):
            pos = [r for r in batch if r[target]]
            neg = [r for r in batch if not r[target]]
            row = dict(day=d,omit=omit,arm=arm,method=method,target=target,
                       positive=len(pos),negative=len(neg),pairs=len(pos)*len(neg))
            for metric in metrics:
                pairs = [(r[metric],v[metric]) for r in pos for v in neg]
                row[metric+'_ties'] = sum(a==b for a,b in pairs)
                row[metric] = mean((a>b)+.5*(a==b) for a,b in pairs) if pairs else ''
            folds.append(row)
assert len(scores)==len(ref)
write('scores',scores)
write('folds',folds)
summary = []
for target,policy,arm,method in product(('known','correct'),('available','common'),('raw','purge'),('full','profile')):
    absent = {(f['day'],f['omit']) for f in folds if f['target']==target and not f['pairs']}
    daily = defaultdict(list)
    for f in folds:
        if f['target']!=target or f['arm']!=arm or f['method']!=method or not f['pairs']:
            continue
        if policy=='common' and (f['day'],f['omit']) in absent:
            continue
        daily[f['day']].append(f)
    for cut,val in [('all','all')]+[(c,d) for c in ('day','omit') for d in sorted(daily)]:
        days = [d for d in daily if cut=='all' or (d==val)==(cut=='day')]
        row = dict(target=target,policy=policy,arm=arm,method=method,cut=cut,value=val,
                   days=len(days),masks=sum(len(daily[d]) for d in days))
        for metric in metrics:
            row[metric]=mean(mean(r[metric] for r in daily[d]) for d in days)
        row.update(logit_change=row['logit']-row['prob'],near_change=row['near']-row['prob'])
        summary.append(row)
    for key in ('logit_change','near_change'):
        diffs = [r[key] for r in summary if r['target']==target and r['policy']==policy and
                 r['arm']==arm and r['method']==method and r['cut']=='omit']
        print(target,policy,arm,method,key,min(diffs),max(diffs))
write('summary',summary)
