"""Catalogue label stress, frozen #2141 fit with separate gallery assignment."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import sys
import warnings

import numpy as np
from scipy.sparse.csgraph import connected_components
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression

here = Path(__file__).resolve().parent
warnings.simplefilter('error', ConvergenceWarning)
root = Path(sys.argv[1])


def read(path, digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


anchors = read(root/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
reference = read(root/'id-sharedmarks-decisions.csv','bfe28976c6532cd7b412650075b4bafe6e3ad0a9faf0a849a6e4d01624e99283')
edges = read(root/'id-pcmfolds-edges.csv','2a9a0c14138c52f5b766816dad8da01102d04c45bfc88bea74ec0f5bfbd84aae')
rows = read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')
clip = np.array([int(r['clip']) for r in rows])
day,y = (np.array([r[k] for r in rows]) for k in ('day','label'))
x = np.array([[float(r[f'x{j}']) for j in range(40)] for r in rows])
pos = {c:i for i,c in enumerate(clip)}
adj = np.zeros((len(clip),len(clip)),dtype=int)
for r in edges:
    adj[pos[int(r['a'])],pos[int(r['b'])]] = 1
n,component = connected_components(adj,directed=False)
block = np.array([clip[component==c].min() for c in component])
clocks = defaultdict(set)
for r in anchors:
    clocks[int(r['component'])].add(int(r['clip']))
B = {tuple(sorted(clip[block==c])) for c in set(block)}
C = {tuple(sorted(g)) for g in clocks.values()}
assert B-C=={(66,77,84)} and C-B=={(66,84),(77,)}
pairs = [(pos[i],pos[j]) for group in sorted(B&C) if len(group)==2
         for i,j in [group] if y[pos[i]]!=y[pos[j]] and '0' not in (y[pos[i]],y[pos[j]])]
assert len(pairs)==37 and all(day[i]==day[j] for i,j in pairs)


def fit(train,labels,q):
    z,t,a,b = x[train],day[train],labels[train],block[train]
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
    return model.predict_proba((delta-mu)/sd)[:,1].reshape(len(q),len(z))


def gallery(prob,train,labels):
    t,a,b = day[train],labels[train],block[train]
    count = Counter(zip(a,b))
    size = np.array([count[k] for k in zip(a,b)])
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


def layouts():
    folds = defaultdict(list)
    for r in reference:
        if '+' not in r['omit']:
            folds[r['date'],r['omit']].append(r)
    for (d,omit),rows in sorted(folds.items()):
        q = np.array([pos[int(r['clip'])] for r in rows])
        train = (day!=d)&(y!=omit)
        assert np.all(day[q]==d) and all(block[i]==int(r['block']) for i,r in zip(q,rows))
        prob = fit(train,y,q)
        base = gallery(prob,train,y)
        assert list(base)==[r['block_base'] for r in rows]
        choices = [(i,j) for i,j in pairs if train[i] and train[j]]
        assert choices
        yield d,omit,q,train,prob,base,choices


def decisions():
    folds = list(layouts())
    assert len(folds)==15 and sum(len(q) for _,_,q,*_ in folds)==583
    assert sum(len(f[-1]) for f in folds)==302
    for d,omit,q,train,prob,base,choices in folds:
        for i,j in choices:
            labels = y.copy()
            labels[[i,j]] = y[[j,i]]
            assert np.array_equal(train,(day!=d)&(labels!=omit))
            assert np.array_equal(labels[q],y[q])
            for group in (day,block):
                assert Counter(zip(group,y))==Counter(zip(group,labels))
            frozen = gallery(prob,train,labels)
            refit = gallery(fit(train,labels,q),train,labels)
            for k,b,v,r in zip(q,base,frozen,refit):
                yield dict(date=d,omit=omit,clip=clip[k],block=block[k],label=y[k],
                           swap=block[i],train_day=day[i],first=clip[i],second=clip[j],
                           first_name=y[i],second_name=y[j],options=len(choices),
                           base=b,gallery=v,refit=r)


def save(name,rows):
    with (here/f'id-labelswap-{name}.csv').open('w') as f:
        out = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


data = list(decisions())
assert len(data)==10592
save('decisions',data)


def summarize(scope,rows,components=False,raw=False):
    from math import fsum
    queries = {(r['block'],r['clip'],r['omit'],r['label']==r['omit']) for r in rows}
    counts = Counter((b,m) for b,c,o,m in queries)
    for before,after in [('base','base'),('base','gallery'),('base','refit'),('gallery','refit')]:
        changes = [r for r in rows if r[before]!=r[after]]
        record = dict(scope=scope,before=before,after=after,rows=len(rows),
                      changed_rows=len(changes),changed_clips=len({r['clip'] for r in changes}),
                      changed_query_blocks=len({r['block'] for r in changes}),
                      changed_train_blocks=len({r['swap'] for r in changes}))
        totals = defaultdict(list)
        for r in rows:
            a,b = r[before],r[after]
            y0 = r['label']
            missing = y0==r['omit']
            weight = 1 if raw else 1/r['options']
            if components:
                weight /= counts[r['block'],missing]
            stats = dict(missing=missing,known=not missing,changed=a!=b,
                         switches=a and b and a!=b,new_refusal=a and not b,new_issue=b and not a,
                         false=missing and b,new_false=missing and not a and b,
                         stopped_false=missing and a and not b,absent_refusal=missing and not b,
                         hit=b==y0,lost=a==y0 and b!=a,gained=b==y0 and b!=a,
                         wrong=not missing and b and b!=y0,known_refusal=not missing and not b)
            for k,v in stats.items():
                if v:
                    totals[k].append(weight)
        for k in stats:
            record[k] = round(fsum(totals[k]),7)
        yield record


def summary():
    yield from summarize('all',data)
    yield from summarize('components',data,components=True)
    for d in sorted({r['date'] for r in data}):
        yield from summarize('only_'+d,[r for r in data if r['date']==d])
        yield from summarize('omit_'+d,[r for r in data if r['date']!=d])
    for key in ('swap','block'):
        for b in sorted({r[key] for r in data}):
            yield from summarize(f'{key}_{b}',[r for r in data if r[key]==b],raw=key=='swap')


save('summary',list(summary()))
