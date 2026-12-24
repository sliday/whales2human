"""Past-only stability of single-name issues under gallery date removal."""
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
    names = np.unique(a)
    by = {}
    for k in names:
        for u in sorted(set(t[a==k])):
            take = (a==k)&(t==u)
            by[k,u] = np.average(prob[:,take],weights=1./size[take],axis=1)
    return by


def budget(rows,eligible,key,num):
    values = sorted((r[key] for r in rows if r[eligible]),reverse=True)
    if not num:
        return [0]*len(rows)
    limit = values[num-1]
    frac = (num-sum(v>limit for v in values))/values.count(limit)
    return [(1 if r[key]>limit else frac if r[key]==limit else 0)*r[eligible] for r in rows]


reasons = ['missing','short','changed','below','keep']
trace = []


def trial(d,omit,q,train):
    by = predict(train,q)
    output = []
    for j,i in enumerate(q):
        def scores(drop):
            return {k:float(np.mean([v[j] for (z,t),v in by.items() if z==k and t!=drop]))
                    for k in sorted({z for z,t in by if t!=drop})}
        full = scores(None)
        top,second = sorted(full.values(),reverse=True)[:2]
        winner = max(full,key=full.get)
        issue = winner if top>second and top>=.80 else ''
        status = 'known' if y[i] in full else 'hidden' if y[i]==omit else 'natural'
        old = ref[d,omit,clip[i]]
        assert (status,issue)==(old['status'],old['fixed'])
        assert abs(float(old['score'])-(top if top>second else 0))<1e-8
        common = dict(day=d,omit=omit,clip=clip[i],actual=y[i],status=status,winner=issue)
        flags = []
        if issue:
            for t in sorted(set(day[train])):
                values = scores(t)
                value = values.get(issue)
                rival = max((v for k,v in values.items() if k!=issue),default=None)
                flag = ('missing' if value is None else 'short' if len(values)<2 else
                        'changed' if rival>=value else 'below' if value<.80 else 'keep')
                flags.append(flag)
                trace.append(dict(**common,removed=t,candidates=len(values),score=value,rival=rival,flag=flag))
        reason = min(flags,key=reasons.index) if flags else 'abstain'
        result = ('hit' if issue==y[i] else 'wrong' if status=='known' else status) if issue else ''
        output.append(dict(**common,score=top,gap=top-second,reason=reason,result=result,
                           base=int(bool(issue)),multi=int(reason not in ('abstain','missing')),
                           kept=int(reason=='keep')))
    for target,pool in [('multi','base'),('kept','base'),('kept','multi')]:
        num = sum(r[target] for r in output)
        for key in ('score','gap'):
            weights = budget(output,pool,key,num)
            assert abs(sum(weights)-num)<1e-8
            for r,w in zip(output,weights):
                r[target+'_'+pool+'_'+key]=w
    return output


def collect():
    for d in sorted(set(day)):
        past = day<d
        q = np.flatnonzero(day==d)
        for omit in ['none']+sorted(set(y[q])&set(y[past])):
            train = past & ~np.isin(block,block[past & (y==omit)])
            if usable(train):
                yield from trial(d,omit,q,train)


def summary(records):
    for panel in ['natural','mask']:
        rows = [r for r in records if (r['omit']=='none')==(panel=='natural')]
        groups = [('all','',rows)]
        for d in sorted({r['day'] for r in rows}):
            groups.extend([('date',d,[r for r in rows if r['day']==d]),
                           ('drop',d,[r for r in rows if r['day']!=d])])
        for scope,key,part in groups:
            for rule in list(rows[0])[list(rows[0]).index('base'):]+reasons[:-1]:
                def count(r):
                    return int(r['reason']==rule) if rule in reasons else r[rule]
                rates = {k:sum(count(r) for r in part if r['result']==k)
                         for k in ['hit','wrong','hidden','natural']}
                yield dict(panel=panel,scope=scope,key=key,rule=rule,n=len(part),
                           issues=sum(rates.values()),**rates)


def write(name,items):
    with (here/f'id-galleryjack-{name}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=items[0],lineterminator='\n')
        out.writeheader()
        out.writerows(items)


records = list(collect())
assert len(records)==len(ref)==449
write('decisions',records)
write('trace',trace)
write('summary',list(summary(records)))
