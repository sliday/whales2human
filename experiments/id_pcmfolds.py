"""Reweight #1538 verification by transitive PCM components."""
from collections import Counter
import csv
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import warnings

import numpy as np
from scipy.sparse.csgraph import connected_components
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression

here = Path(__file__).resolve().parent
warnings.simplefilter('error',ConvergenceWarning)
base = here/'id-pooledlag-features.csv'
assert sha256(base.read_bytes()).hexdigest()=='3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8'
with base.open() as f:
    rows = list(csv.DictReader(f))
clip = np.array([int(r['clip']) for r in rows])
day,y = (np.array([r[k] for r in rows]) for k in ('day','label'))
x = np.array([[float(r[f'x{j}']) for j in range(40)] for r in rows])
pos = {c:i for i,c in enumerate(clip)}
adj = np.zeros((len(clip),len(clip)),dtype=int)
with (here/'id-pcmfolds-edges.csv').open() as f:
    for r in csv.DictReader(f):
        adj[pos[int(r['a'])],pos[int(r['b'])]] = 1
n,component = connected_components(adj,directed=False)
block = np.array([clip[component==c].min() for c in component])
sizes = Counter(block)
mixed = {b for b in sizes if len(set(y[block==b]))>1}
assert all(len(set(day[block==b]))==1 for b in sizes)
assert all((sizes[b]==1)==(r['clean']=='1') for b,r in zip(block,rows))
assert sum(v for v in sizes.values() if v>1)==105
print('edges mixed_edges blocks sizes mixed_blocks mixed_clips',adj.sum(),
      (adj*(y[:,None]!=y)).sum(),n,sorted(Counter(sizes.values()).items()),
      len(mixed),sum(sizes[b] for b in mixed))
folds = {}
for d in sorted(set(day)):
    eligible = {a for a in set(y) if len(set(day[y==a])-{d})>=2}
    q = np.flatnonzero((day==d)&np.isin(y,sorted(eligible)))
    if len(set(y[q]))>=2:
        folds[d] = q
    v = set(block[day==d])
    print(d,'clips blocks mixed_blocks supported_clips supported_blocks',
          (day==d).sum(),len(v),len(v & mixed),len(q),len(set(block[q])))
assert len(folds)==6 and sum(map(len,folds.values()))==190


def predict(train,q,weighted):
    z,t,a,b = x[train],day[train],y[train],block[train]
    i,j = np.triu_indices(len(z),1)
    keep = t[i]!=t[j]
    i,j = i[keep],j[keep]
    same = a[i]==a[j]
    # One unit per cross-date component pair within its label cell.
    # A component has exactly one date, so every endpoint product is complete.
    endpoints = list(zip(a,b))
    count = Counter(endpoints)
    size = np.array([count[k] if weighted else 1 for k in endpoints])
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
    return np.where((top>=.8)&(top>second),names[ranked.argmax(1)],'')


def trials():
    for d,q in folds.items():
        masks = [(a,) for a in sorted(set(y[q]))]
        masks.extend(combinations(('5560','5561','5703','5727'),2))
        for omit in masks:
            hidden = np.isin(y,omit)
            base_train = (day!=d)&~hidden
            purge = base_train&~np.isin(block,block[hidden])
            assert set(y[purge])==set(y[base_train])==set(y)-set(omit)
            original = predict(base_train,q,False)
            weighted = predict(base_train,q,True)
            purged = weighted if np.array_equal(purge,base_train) else predict(purge,q,True)
            for i,a,b,c in zip(q,original,weighted,purged):
                yield dict(date=d,clip=clip[i],block=block[i],mixed=int(block[i] in mixed),
                           label=y[i],omit='+'.join(omit),missing=int(hidden[i]),
                           gallery=int(base_train.sum()),removed=int((base_train&~purge).sum()),
                           original=a,weighted=b,purged=c)


data = list(trials())
with (here/'id-pcmfolds-decisions.csv').open('w') as f:
    writer = csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(data)


def summarize(key,subset):
    m = [r for r in subset if r['missing']]
    k = [r for r in subset if not r['missing']]
    cm,ck = Counter(r['block'] for r in m),Counter(r['block'] for r in k)
    print(key,len(m),len(cm),len(k),len(ck))
    for model in ('original','weighted','purged'):
        false = [r for r in m if r[model]]
        right = [r for r in k if r[model]==r['label']]
        wrong = [r for r in k if r[model] and r[model]!=r['label']]
        f = sum(1/cm[r['block']] for r in false)
        h = sum(1/ck[r['block']] for r in right)
        w = sum(1/ck[r['block']] for r in wrong)
        rates = [num/den if den else np.nan for num,den in
                 ((f,len(cm)),(h,len(ck)),(h,h+w))]
        print(model,len(false),len(right),len(wrong),*(f'{100*v:.3f}' for v in rates))


print('slice missing_trials missing_blocks known_trials known_blocks')
print('model false hits wrong block_pct(false coverage precision)')
for key,group in [('one',[r for r in data if '+' not in r['omit']]),
                  ('two',[r for r in data if '+' in r['omit']]),
                  ('pair',[r for r in data if r['omit']=='5560+5561'])]:
    removed = {(r['date'],r['omit']):r['removed'] for r in group}
    print(key,'folds, folds with purge, removed range',len(removed),
          sum(n>0 for n in removed.values()),min(removed.values()),max(removed.values()))
    summarize(key,group)
    for field in ('date','label','mixed','omit'):
        for value in sorted({r[field] for r in group}):
            summarize(key+' '+field+'='+str(value),[r for r in group if r[field]==value])
    for d in folds:
        summarize(key+' without '+d,[r for r in group if r['date']!=d])
