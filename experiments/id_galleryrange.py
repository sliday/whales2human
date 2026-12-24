"""Coupled random single-clip galleries with frozen training."""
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

frozen = read(Path(sys.argv[1])/'id-priorcut-decisions.csv','09bb3e2cdcbcc030005ef34778e85d649f0a5f25f9cbaea162f28ccd744c7783')
ref = {(r['date'],r['omit'],int(r['clip'])):r for r in frozen}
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
    return prob,size


def calls(scores):
    ordered = np.sort(scores,axis=0)
    if len(ordered)<2:
        return np.zeros(scores.shape[1:],dtype=int)
    return np.where((ordered[-1]>=.8)&(ordered[-1]>ordered[-2]),1+scores.argmax(axis=0),0)


def trial(d,omit,q,train):
    prob,size = predict(train,q)
    a,t = y[train],day[train]
    names = np.unique(a)
    refs = {}
    for k in names:
        for u in sorted(set(t[a==k])):
            take = np.flatnonzero((a==k)&(t==u))
            take = take[np.argsort(clip[train][take])]
            order = keys[:,train][:,take]
            index = take[order.argmin(axis=1)]
            full = np.average(prob[:,take],weights=1./size[take],axis=1)
            refs[k,u] = np.vstack([full,prob[:,take[0]],prob[:,index].T])
    def leaders(drop):
        values = []
        for k in names:
            keep = [v for (label,u),v in refs.items() if label==k and u!=drop]
            values.append(np.mean(keep,axis=0) if keep else np.full((draws+2,len(q)),-1.))
        if sum(v[0,0]>=0 for v in values)<2:
            return np.zeros((draws+2,len(q)),dtype=int)
        return calls(np.stack(values))
    base = leaders(None)
    veto = base.copy()
    for u in sorted(set(t)):
        veto[leaders(u)!=base] = 0
    codes = np.array(['']+list(names))
    for rule,pred in [('base',base),('veto',veto)]:
        for j,i in enumerate(q):
            old = frozen_rare[d,omit,clip[i]]
            for z,k in enumerate(['full','single']):
                assert codes[pred[z,j]]==old[k+'_'+rule]
        truth = np.array([list(codes).index(k) if k in codes else -1 for k in y[q]])
        known = truth>0
        hidden = y[q]==omit
        hit = pred==truth
        bad = (pred>0)&~hit
        is5703 = pred==list(codes).index('5703') if '5703' in names else np.zeros_like(hit)
        stats = dict(hit=hit,errors=bad,wrong=bad&known,hidden=bad&hidden,
                     absent=bad&~(known|hidden),refused=pred==0,
                     hit5703=hit&is5703,false5703=bad&is5703)
        assert np.all(stats['wrong']|stats['hidden']|stats['absent']|hit|(pred==0))
        for scope in ['all','drop18']:
            if scope=='drop18' and d=='2005-02-18':
                continue
            dst = totals['natural' if omit=='none' else 'masks',rule,scope]
            for metric,v in stats.items():
                dst[metric] += v.sum(axis=1)


def summarize():
    for (panel,rule,scope),stats in totals.items():
        for metric,values in stats.items():
            full,first = values[:2]
            v = values[2:]
            p5,p50,p95 = np.quantile(v,[.05,.5,.95])
            yield dict(panel=panel,rule=rule,scope=scope,metric=metric,full=full,
                       first=first,minimum=v.min(),p5=p5,median=p50,p95=p95,
                       maximum=v.max(),below_full=(v<full).sum(),above_full=(v>full).sum())


def save(key,rows):
    with (here/f'id-galleryrange-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


from collections import defaultdict
rare = Path(sys.argv[2]) if len(sys.argv)>2 else here/'id-galleryrare-decisions.csv'
frozen_rare = {(r['day'],r['omit'],int(r['clip'])):r for r in
               read(rare,'622ae68d1095db511add29134f57e7bc9bfb908411aed2b916bd866ebd6e246e')}
draws = 2000
assert len(set(clip))==231
keys = np.empty((draws,len(clip)))
keys[:,np.argsort(clip)] = np.random.Generator(np.random.PCG64(2320)).random(keys.shape)
totals = defaultdict(lambda:defaultdict(lambda:np.zeros(draws+2,dtype=int)))
n = 0
for d in sorted(set(day)):
    past = day<d
    q = np.flatnonzero(day==d)
    for omit in ['none']+sorted(set(y[q])&set(y[past])):
        train = past & ~np.isin(block,block[past & (y==omit)])
        if usable(train):
            trial(d,omit,q,train)
            n += len(q)
assert n==len(frozen_rare)==449
save('summary',list(summarize()))
save('draws',[dict(panel=p,rule=r,scope=s,draw=i-1,**{k:v[i] for k,v in cell.items()})
              for (p,r,s),cell in totals.items() for i in range(2,draws+2)])
