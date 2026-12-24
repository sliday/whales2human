"""Count historical same-mask support without estimating gap cutoffs."""
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy.sparse.csgraph import connected_components
from sklearn.linear_model import LogisticRegression


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


here = Path(__file__).resolve().parent
rows = read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')
edges = read(Path(sys.argv[1])/"id-pcmfolds-edges.csv",'2a9a0c14138c52f5b766816dad8da01102d04c45bfc88bea74ec0f5bfbd84aae')
clip = np.array([int(r['clip']) for r in rows])
day,y = (np.array([r[k] for r in rows]) for k in ('day','label'))
pos = {c:i for i,c in enumerate(clip)}
adj = np.zeros((len(clip),len(clip)),dtype=int)
for r in edges:
    adj[pos[int(r['a'])],pos[int(r['b'])]] = 1
_,component = connected_components(adj,directed=False)
block = np.array([clip[component==c].min() for c in component])
assert all(len(set(day[block==b]))==1 for b in set(block))


def usable(mask):
    return len(set(y[mask]))>=2 and any(len(set(day[mask & (y==k)]))>=2 for k in set(y[mask]))

x = np.array([[float(r[f'x{j}']) for j in range(40)] for r in rows])


# #2141 verifier with component-weighted scores stored per name and day.
def predict(train,q):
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
    by = {}
    for k in names:
        for u in sorted(set(t[a==k])):
            take = (a==k)&(t==u)
            by[k,u] = np.average(prob[:,take],weights=1./size[take],axis=1)
    return by


def count(d,omit):
    past = day<d
    train = past & ~np.isin(block,block[past & (y==omit)])
    if not usable(train):
        return None
    query = np.flatnonzero(day==d)
    by = predict(train,query)
    def leaders(drop):
        names = sorted({k for k,t in by if t!=drop})
        if len(names)<2:
            return np.full(len(query),'')
        scores = np.stack([np.mean([v for (k,t),v in by.items() if k==name and t!=drop],axis=0)
                           for name in names])
        second,top = np.sort(scores,axis=0)[-2:]
        return np.where((top>=.8)&(top>second),np.array(names)[scores.argmax(axis=0)],'')
    original = leaders(None)
    keep = original!=''
    for t in sorted(set(day[train])):
        keep &= leaders(t)==original
    if (d,omit) in target:
        for i,k,v in zip(query,original,keep,strict=True):
            r = target[d,omit][clip[i]]
            assert k==r['winner'] and v==bool(int(r['kept']))
    return len(query),int((original!='').sum()),int(keep.sum())


from collections import defaultdict
target = defaultdict(dict)
path = Path(sys.argv[2]) if len(sys.argv)>2 else here/'id-galleryjack-decisions.csv'
for r in read(path,'94ca34d2e7fd86ca92b091004edc9e13f065d01d19240ac789c7c9a5fd3fff3f'):
    target[r['day'],r['omit']][int(r['clip'])]=r

history = {}
rows = []
for d,omit in sorted(target):
    stats = []
    for t in sorted(set(day[day<=d])):
        if (t,omit) not in history:
            history[t,omit]=count(t,omit)
        if t<d and history[t,omit]:
            stats.append(history[t,omit])
    n,base,veto = history[d,omit]
    earlier = sum(b>0 for _,b,_ in stats)
    passed = sum(v for _,_,v in stats)
    calls = sum(b for _,b,_ in stats)
    ready = earlier>=2 and 0<passed<calls
    rows.append(dict(day=d,omit=omit,prior_folds=len(stats),prior_days_with_calls=earlier,
                     prior_queries=sum(q for q,_,_ in stats),prior_calls=calls,prior_kept=passed,
                     ready=int(ready),n=n,calls=base,kept=veto,contrast=int(ready and 0<veto<base)))

for r in rows:
    sub = target[r['day'],r['omit']].values()
    for name in ('base','kept'):
        r[name+'_errors'] = sum(int(t[name]) for t in sub if t['result']!='hit')

with (here/'id-galleryfuture-support.csv').open('w',newline='') as f:
    out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
    out.writeheader()
    out.writerows(rows)
