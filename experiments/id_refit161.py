"""Post hoc pair ablation for T-2207. See id-refit161.md."""
from collections import Counter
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
    with (here/f'id-refit161-{key}.csv').open('w') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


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
def fit(train,q,ablation="none"):
    z,t,a,b = x[train],day[train],y[train],block[train]
    i,j = np.triu_indices(len(z),1)
    keep = t[i]!=t[j]
    positive = (a[i]=="5703")&(a[j]=="5703")
    if ablation=="all":
        keep &= ~positive
    elif ablation=="touch":
        keep &= ~(positive & ((b[i]==161)|(b[j]==161)))
    else:
        assert ablation=="none"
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


parent = Path(sys.argv[2]) if len(sys.argv)>2 else here
baseline = read(parent/'id-blockinfluence-baseline.csv','4e4cbde464682c6718716b93090e12ed96817acaeceb83c7d9033067ab3248d5')
support = read(parent/'id-blockinfluence-support.csv','b42a81a2e696a8ac7f2590081ca695b6b7efc738fe00ca1ca45c535deafac6fd')
changes = read(parent/'id-blockinfluence-changes.csv','3d9b5e474dab06fda5e85e99f75c9376e663e09a7a9aae0cd6339e18226accdd')
changed = {(r['date'],r['omit'],r['clip'],r['method']):r['current'] for r in changes if r['removed']=='161'}


def counts(mask):
    t = day[mask & (y=='5703')]
    i,j = np.triu_indices(len(t),1)
    return len(t),len(set(t)),int((t[i]!=t[j]).sum())


def cases():
    folds = [r for r in support if r['removed']=='161']
    assert len(folds)==11
    for fold in folds:
        d,omit = fold['date'],fold['omit']
        queries = [r for r in baseline if r['date']==d and r['omit']==omit]
        q = np.array([pos[int(r['clip'])] for r in queries])
        mask = (day!=d)&(y!=omit)
        keep = mask & (block!=161)
        assert mask.sum()-keep.sum()==1 and y[pos[161]]=='5703'
        before,after = counts(mask),counts(keep)
        assert before[2]>after[2]
        print('support',d,omit,*before,*after)
        p = fit(mask,q)
        views = dict(base=decide(mask,p),gallery=decide(keep,p[:,block[mask]!=161]),
                     refit=decide(keep,fit(keep,q)),positive=decide(mask,fit(mask,q,'all')),
                     touch=decide(mask,fit(mask,q,'touch')))
        if after[2]==0:
            np.testing.assert_array_equal(views['positive'],views['touch'])
        for j,r in enumerate(queries):
            outputs = {k:v[j] for k,v in views.items()}
            assert outputs['base']==r['original']
            for key in ('gallery','refit'):
                assert outputs[key]==changed.get((d,omit,r['clip'],key),r['original'])
            yield dict(date=d,omit=omit,clip=r['clip'],label=r['label'],
                       pairs_before=before[2],pairs_after=after[2],**outputs)


def show(scope,rows):
    known = [r for r in rows if r['label']!=r['omit']]
    missing = [r for r in rows if r['label']==r['omit']]
    losses = [r for r in known if r['base']==r['label']!=r['refit']]
    for key in ('base','gallery','refit','positive','touch'):
        print(scope,key,len(known),sum(r[key]==r['label'] for r in known),
              sum(bool(r[key]) and r[key]!=r['label'] for r in known),
              sum(r['base']==r['label']!=r[key] for r in known),
              sum(r['base']!=r['label']==r[key] for r in known),
              len(missing),sum(bool(r[key]) for r in missing),
              sum(bool(r['base']) and not r[key] for r in missing),
              sum(not r['base'] and bool(r[key]) for r in missing),
              sum(r[key]!=r['label'] for r in losses),
              sum(r[key]==r['refit'] for r in losses),
              sum(r[key]!=r['base']==r['refit'] for r in rows),
              sum(r[key]!=r['refit'] for r in rows))


print('support date omit original clips dates pairs remaining clips dates pairs')
data = list(cases())
write('decisions',data)
print('scope method known hits wrong lost gained missing false withdrawn new shared_losses',
      'same_output_on_losses extra_changes different_from_refit')
show('all',data)
show('no_pairs',[r for r in data if not r['pairs_after']])
show('remain',[r for r in data if r['pairs_after']])
for d,o in sorted({(r['date'],r['omit']) for r in data}):
    show(d+'_'+o,[r for r in data if r['date']==d and r['omit']==o])
