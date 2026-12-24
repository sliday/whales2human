"""Refit the component-weighted verifier on type-held and matched galleries."""
from collections import Counter
import csv
from functools import lru_cache
from pathlib import Path
import runpy
import sys
import warnings

import numpy as np
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression

here = Path(__file__).resolve().parent
warnings.simplefilter('error', ConvergenceWarning)
src = runpy.run_path(str(here/'id_typehold_support.py'))
clip,day,y,block,rows,kind = (src[k] for k in ('clip','day','y','block','rows','t'))
features = np.array([[float(r[f'x{j}']) for j in range(40)] for r in rows])
original = src['read'](Path(sys.argv[2]),'bfe28976c6532cd7b412650075b4bafe6e3ad0a9faf0a849a6e4d01624e99283')
ref = {(int(r['clip']),r['omit']):r['block_base'] for r in original if '+' not in r['omit']}


# #2141 component-weighted verifier, shared for full and pulse-only.
@lru_cache(maxsize=256)
def predict(mask,date,model):
    train = np.frombuffer(mask,dtype=bool)
    q = np.flatnonzero(day==date)
    x = features if model=='full' else features[:,9:]
    z,t,a,b = x[train],day[train],y[train],block[train]
    i,j = np.triu_indices(len(z),1)
    keep = t[i]!=t[j]
    i,j = i[keep],j[keep]
    same = a[i]==a[j]
    # One unit per cross-date component pair within its label cell.
    # A component has exactly one date, so every endpoint product is complete.
    endpoints = list(zip(a,b))
    count = Counter(endpoints)
    size = np.array([count[k] for k in endpoints])
    mass = 1./(size[i]*size[j])
    code = np.unique(a,return_inverse=True)[1]
    cell = np.minimum(code[i],code[j])*len(z)+np.maximum(code[i],code[j])
    w = mass/np.bincount(cell,weights=mass)[cell]
    assert len(set(same))==2
    for s in (True,False):
        w[same==s] *= len(z)/(2*w[same==s].sum())
    d = abs(z[i]-z[j])
    mu = np.average(d,axis=0,weights=w)
    sd = np.sqrt(np.average((d-mu)**2,axis=0,weights=w))
    sd[np.ptp(d,axis=0)==0] = 1
    model = LogisticRegression(solver='lbfgs',C=1,max_iter=2000,tol=1e-9)
    model.fit((d-mu)/sd,same,sample_weight=w)
    delta = abs(x[q,None,:]-z).reshape(-1,z.shape[1])
    prob = model.predict_proba((delta-mu)/sd)[:,1].reshape(len(q),len(z))
    names = np.unique(a)
    scores = []
    for k in names:
        by_day = []
        for u in sorted(set(t[a==k])):
            take = (a==k)&(t==u)
            by_day.append(np.average(prob[:,take],weights=1./size[take],axis=1))
        scores.append(np.mean(by_day,axis=0))
    ranked = np.array(scores).T
    second,top = np.sort(ranked,axis=1)[:,-2:].T
    return dict(zip(q,np.where((top>=.8)&(top>second),names[ranked.argmax(1)],'')))


def controls(cells,touch,rng):
    for _ in range(32):
        drop = set()
        for key,pool in sorted(cells.items()):
            hit = sorted(touch.intersection(pool))
            if not hit:
                continue
            others = sorted(set(pool)-touch)
            n = min(len(hit),len(others))
            drop.update(rng.choice(others,n,replace=False))
            if n<len(hit):
                drop.update(rng.choice(hit,len(hit)-n,replace=False))
        assert len(drop)==len(touch)
        yield drop


def trials(purge):
    rng = np.random.default_rng(2144)
    seen = set()
    for d,omit,k,q,train,cells,touch,keep,reason in src['folds']():
        if not purge:
            baseline = predict(train.tobytes(),d,'full')
            for i in q:
                key = (clip[i],omit)
                assert key not in seen and baseline[i]==ref[key]
                seen.add(key)
        if reason!='ok':
            continue
        if purge:
            hidden = set(block[y==omit])
            train &= ~np.isin(block,list(hidden))
            keep &= train
            touch -= hidden
            cells = {key:sorted(set(pool)-hidden) for key,pool in cells.items()}
            if not touch or set(y[keep])!=set(y)-{omit}:
                continue
        strict = all(2*len(touch.intersection(pool))<=len(pool) for pool in cells.values())
        if purge and not strict:
            continue
        assert set(y[keep])==set(y[train])==set(y)-{omit}
        assert k not in kind[keep] and not set(block[keep]).intersection(block[q])
        drops = list(controls(cells,touch,rng))
        matched = []
        for drop in drops:
            assert strict==(not bool(touch.intersection(drop)))
            mask = train & ~np.isin(block,list(drop))
            assert Counter(zip(day[mask],y[mask]))==Counter(zip(day[keep],y[keep]))
            matched.append(mask.tobytes())
        for model in ['full','pulse']:
            intact = predict(train.tobytes(),d,model)
            held = predict(keep.tobytes(),d,model)
            draws = [predict(mask,d,model) for mask in matched]
            for i in q:
                controls_i = [r[i] for r in draws]
                yield dict(purged=int(purge),strict=int(strict),model=model,date=d,omit=omit,
                           clip=clip[i],block=block[i],label=y[i],missing=int(y[i]==omit),type=k,
                           gallery=train.sum(),removed=train.sum()-keep.sum(),removed_blocks=len(touch),
                           forced=len(touch.intersection(drops[0])),distinct=len(set(matched)),
                           intact=intact[i],held=held[i],
                           matched_issued=sum(bool(v) for v in controls_i)/32,
                           matched_hit=controls_i.count(y[i])/32,
                           draws=' '.join(v or '-' for v in controls_i))
    if not purge:
        assert len(ref)==len(seen)==583
        print('verified',len(seen),'#2144 single exclusions')


def report(name,subset):
    missing = [r for r in subset if r['missing']]
    known = [r for r in subset if not r['missing']]
    def rates(key):
        if key=='matched':
            false = sum(r['matched_issued'] for r in missing)
            hit = sum(r['matched_hit'] for r in known)
            wrong = sum(r['matched_issued'] for r in known)-hit
        else:
            false = sum(bool(r[key]) for r in missing)
            hit = sum(r[key]==r['label'] for r in known)
            wrong = sum(bool(r[key]) for r in known)-hit
        return false,hit,wrong,len(known)-hit-wrong
    print(name,len(missing),len(known),*(v for a in ('intact','held','matched') for v in rates(a)))


data = list(trials(False))+list(trials(True))
with (here/'id-typehold-decisions.csv').open('w') as f:
    writer = csv.DictWriter(f, fieldnames=data[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(data)
for name,sub in [('strict',[r for r in data if r['strict'] and not r['purged']]),
                 ('all',[r for r in data if not r['purged']]),
                 ('partial',[r for r in data if not r['strict']]),
                 ('purged',[r for r in data if r['purged']])]:
    for model in ['full','pulse']:
        group = [r for r in sub if r['model']==model]
        if name in ('strict','all'):
            assert (sum(r['missing'] for r in group),len(group))==dict(strict=(23,81),all=(37,185))[name]
        print(name,model,'clips',len({r['clip'] for r in group}),'blocks',len({r['block'] for r in group}))
        print('group missing known | false correct wrong withheld (intact, held, matched)')
        report('total',group)
        for k in ['date','omit','type']:
            for value in sorted({r[k] for r in group}):
                report(k+'_'+value,[r for r in group if r[k]==value])
                if k=='date':
                    report('drop_'+value,[r for r in group if r[k]!=value])
