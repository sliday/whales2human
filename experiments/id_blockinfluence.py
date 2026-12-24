"""One PCM component at a time on the original #2144 single exclusions."""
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


def write(key,rows):
    with (here/f'id-blockinfluence-{key}.csv').open('w') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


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
assert all(len(set(day[block==b]))==1 for b in set(block))


# #2141 fit with the pair probabilities exposed for the gallery-only control.
def fit(train,q):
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
    return prob


def decide(train,prob):
    a,t,b = y[train],day[train],block[train]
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


def transition(label,omit,before,after):
    if label==omit:
        return 'false_switch' if before and after else ('withdrawn' if before else 'new_false')
    key = lambda a: 'hit' if a==label else ('wrong' if a else 'none')
    return key(before)+'_to_'+key(after)


def run():
    folds = defaultdict(list)
    for r in reference:
        if '+' not in r['omit']:
            folds[r['date'],r['omit']].append(r)
    assert len(folds)==15
    support,changes,baseline = [],[],[]
    for (d,omit),rows in sorted(folds.items()):
        q = np.array([pos[int(r['clip'])] for r in rows])
        train = (day!=d)&(y!=omit)
        assert np.all(day[q]==d) and len(set(q))==len(q)
        prob = fit(train,q)
        base = decide(train,prob)
        assert list(base)==[r['block_base'] for r in rows]
        for i,b in zip(q,base):
            baseline.append(dict(date=d,omit=omit,clip=clip[i],label=y[i],original=b))
        cells = set(zip(day[train],y[train]))
        missing = y[q]==omit
        counts = dict(trials=len(q),missing=int(missing.sum()),false=int(((base!='')&missing).sum()),
                      hits=int((base==y[q]).sum()),wrong=int(((base!='')&~missing&(base!=y[q])).sum()))
        for removed in sorted(set(block[train])):
            drop = train & (block==removed)
            keep = train & ~drop
            gallery_day = day[drop][0]
            lost = sorted(a for _,a in cells-set(zip(day[keep],y[keep])))
            lost_names = sorted(set(y[train])-set(y[keep]))
            classes = len(set(y[keep]))>1 and any(len(set(day[keep&(y==a)]))>1 for a in set(y[keep]))
            status = 'lost_day' if lost else 'same_days'
            if lost_names or not classes:
                status = 'unsupported'
            meta = dict(date=d,omit=omit,removed=int(removed),gallery_day=gallery_day,status=status)
            support.append(dict(**meta,removed_clips=int(drop.sum()),removed_names=' '.join(sorted(y[drop])),
                                lost_days=' '.join(lost),lost_names=' '.join(lost_names),
                                pair_classes=int(classes),**counts))
            if status=='unsupported':
                continue
            assert np.array_equal(np.flatnonzero(train)[~drop[train]],np.flatnonzero(keep))
            for method,probs in [('refit',fit(keep,q)),('gallery',prob[:,~drop[train]])]:
                output = decide(keep,probs)
                for i,b,a in zip(q,base,output):
                    if b!=a:
                        changes.append(dict(**meta,method=method,clip=clip[i],label=y[i],original=b,
                                            current=a,transition=transition(y[i],omit,b,a)))
    assert len(baseline)==583
    write('baseline',baseline)
    write('support',support)
    write('changes',changes)


if __name__=='__main__':
    run()
