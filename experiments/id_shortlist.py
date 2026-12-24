"""T-2218. Conditional review lists for natural historical queries."""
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


reference = read(root/'id-frontier-witnesses.csv','e0f51bff49b0dcfda37f3dac7fd61194b697a1499aa5eebca5c662d247d02bf6')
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
    return names,ranked


def write(key,rows):
    with (here/f'id-shortlist-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def run():
    past = {int(r['clip']):r for r in reference if r['schedule']=='natural'}
    trials = []
    for d in sorted(set(day[pos[c]] for c in past)):
        q = np.flatnonzero(day==d)
        names,scores = predict(day<d,q)
        counts = Counter(y[day<d])
        freq = sorted(names,key=lambda k:(-counts[k],k))
        for i,s in zip(q,scores):
            ref = past[clip[i]]
            order = np.argsort(-s,kind='stable')
            ids = list(names[order])
            w = ids[0]
            top,second = s[order[:2]]
            assert ref['winner']==w and ref['label']==y[i]
            assert abs(float(ref['top'])-top)<1e-12 and abs(float(ref['gap'])-(top-second))<1e-12
            assert ref['raw']==(w if top>=.8 else '')
            rank = ids.index(y[i])+1 if y[i] in ids else 0
            assert bool(rank)==(ref['status']=='known')
            trials.append(dict(date=d,clip=clip[i],block=block[i],weight=1/int(sum(block==block[i])),
                actual=y[i],winner=w,called=int(bool(ref['raw'])),rank=rank,size=len(ids),
                ranked=' '.join(ids),scores=' '.join(map(str,s[order])),
                tied=int(len(set(s))<len(s)),counts=' '.join(str(counts[k]) for k in freq),
                frequency=' '.join(freq),fixed=' '.join([w]+[k for k in freq if k!=w])))
    assert len(trials)==len(past)==144
    print('Ranks',Counter(r['rank'] for r in trials),'tied',sum(r['tied'] for r in trials))
    return trials


def evaluate(trials,k):
    pool = [r for r in trials if r['size']>k]
    for r in pool:
        a = r['actual']
        missed = r['rank']>1
        members = [x for x in pool if (x['date'],x['winner'])==(r['date'],r['winner'])]
        out = dict(k=k,**r,hit=int(1<=r['rank']<=k),extra=int(1<r['rank']<=k),
                   remaining=int(r['rank']>k),freq=int(a in r['frequency'].split()[:k]),
                   fill=int(a in r['fixed'].split()[1:k]))
        for key,donors in [('all',members),('err',[x for x in members if x['rank']>1])]:
            options = [a in x['ranked'].split()[1:k] for x in donors]
            out[key+'_donors'] = len(donors)
            out[key+'_available'] = sum(options)
            out[key+'_expected'] = sum(options)/len(options) if missed else 0
            out[key+'_variable'] = int(missed and len(set(options))>1)
        yield out


def summarize(rows):
    for k in (2,3):
        pool = [r for r in rows if r['k']==k]
        splits = [('all',pool)]
        for field in ('date','actual','called','size'):
            for v in sorted(set(r[field] for r in pool)):
                splits.append((field+'='+str(v),[r for r in pool if r[field]==v]))
                if field=='date':
                    splits.append(('drop='+v,[r for r in pool if r[field]!=v]))
        for method in ('clip','component'):
            for split,group in splits:
                stats = Counter()
                for r in group:
                    w = r['weight'] if method=='component' else 1
                    stats.update({key:w*val for key,val in dict(queries=1,enrolled=int(r['rank']>0),
                        new=int(r['rank']==0),miss=int(r['rank']>1),reviews=k,saved=r['size']-k,
                        **{key:r[key] for key in ('hit','extra','remaining','freq','fill',
                        'all_expected','err_expected','all_variable','err_variable')}).items()})
                if split=='all' or (method=='clip' and (split.startswith('date') or split.startswith('called'))):
                    print(k,method,split,*[round(x,3) for x in stats.values()])
                yield dict(k=k,method=method,split=split,**stats)


if __name__=='__main__':
    rows = run()
    detail = [out for k in (2,3) for out in evaluate(rows,k)]
    write('decisions',detail)
    print('k method split queries enrolled new miss reviews saved hit extra remaining freq fill all_exp err_exp all_var err_var')
    write('summary',list(summarize(detail)))
