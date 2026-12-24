"""Chronological score versus margin ordering on the #2198 folds."""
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


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


reference = read(root/'id-priorcut-decisions.csv','09bb3e2cdcbcc030005ef34778e85d649f0a5f25f9cbaea162f28ccd744c7783')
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
assert all(len(set(day[block==b]))==1 for b in set(block))
# #2141 weighted verifier with raw maxima exposed for historical calibration.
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
    scores = []
    for k in names:
        by_day = []
        for u in sorted(set(t[a==k])):
            take = (a==k)&(t==u)
            by_day.append(np.average(prob[:,take],weights=1./size[take],axis=1))
        scores.append(np.mean(by_day,axis=0))
    ranked = np.array(scores).T
    second,top = np.sort(ranked,axis=1)[:,-2:].T
    return np.where(top>second,top,0),names[ranked.argmax(1)],top-second


def score():
    folds = defaultdict(list)
    for r in reference:
        folds[r['date'],r['omit']].append(r)
    for (date,omit),rows in sorted(folds.items()):
        q = np.array([pos[int(r['clip'])] for r in rows])
        assert set(q)==set(np.flatnonzero(day==date))
        past = day<date
        train = past & ~np.isin(block,block[past & (y==omit)])
        assert omit not in y[train]
        top,winner,gap = predict(train,q)
        n = int((top>=.8).sum())
        choices = {}
        for key,score in [('raw',top),('margin',gap)]:
            order = sorted(np.flatnonzero(gap>0),key=lambda j:(-score[j],clip[q[j]]))
            if len(order)<n:
                raise ValueError('Insufficient unique winners')
            if 0<n<len(order) and score[order[n-1]]==score[order[n]]:
                print('tie',date,omit,key)
            choices[key] = set(order[:n])
        for j,r in enumerate(rows):
            assert y[q[j]]==r['actual'] and int(r['block'])==block[q[j]]
            status = 'known' if y[q[j]] in y[train] else ('hidden' if y[q[j]]==omit else 'natural')
            assert status==r['status']
            assert abs(float(r['score'])-top[j])<1e-12
            out = {k:winner[j] if j in ix else '' for k,ix in choices.items()}
            assert out['raw']==r['fixed']
            yield dict(date=date,omit=omit,clip=r['clip'],label=r['actual'],
                       status=status,supported=int(r['supported']),top=top[j],gap=gap[j],**out)


def report(scope,rows):
    known = [r for r in rows if r['status']=='known']
    for method in ('raw','margin'):
        hits = sum(r[method]==r['label'] for r in known)
        wrong = sum(bool(r[method]) and r[method]!=r['label'] for r in known)
        lost = sum(r['raw']==r['label']!=r[method] for r in known)
        gained = sum(r['raw']!=r['label']==r[method] for r in known)
        counts = []
        for status in ('hidden','natural'):
            part = [r for r in rows if r['status']==status]
            counts.extend([len(part),sum(bool(r[method]) for r in part)])
        print(scope,method,sum(bool(r[method]) for r in rows),len(known),hits,wrong,len(known)-hits-wrong,
              lost,gained,*counts)


data = list(score())
with (here/'id-cohortnorm-forward.csv').open('w') as f:
    writer = csv.DictWriter(f, fieldnames=data[0],lineterminator='\n')
    writer.writeheader()
    writer.writerows(data)
print('scope method issued known correct wrong withheld lost gained hidden false natural false')
for panel in ('masked','supported','natural'):
    subset = [r for r in data if (r['omit']=='none')==(panel=='natural') and
              (panel!='supported' or r['supported'])]
    report(panel,subset)
    for d in sorted({r['date'] for r in subset}):
        dayrows = [r for r in subset if r['date']==d]
        report(panel+'_day_'+d,dayrows)
        report(panel+'_drop_'+d,[r for r in subset if r['date']!=d])
        if panel=='masked':
            for omit in sorted({r['omit'] for r in dayrows}):
                report('fold_'+d+'_'+omit,[r for r in dayrows if r['omit']==omit])
