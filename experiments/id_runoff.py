"""T-2221. Direct reranking on common earlier dates."""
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


reference = read(root/'id-shortlist-decisions.csv','87b6f2cc51aa305e9ea78223037038d93ac06b6385b950437889a984cfc5597a')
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
def write(key,rows):
    with (here/f'id-runoff-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def direct(train,query):
    a,d,b,z = y[train],day[train],block[train],x[train]
    if len(set(a))<2:
        return np.full(len(query),.5)
    groups = defaultdict(list)
    for i,k in enumerate(zip(a,d,b)):
        groups[k].append(i)
    w = np.empty(len(a))
    for (name,date,_),ix in groups.items():
        w[ix] = len(a)/(2*len(set(d[a==name]))*len(set(b[(a==name)&(d==date)]))*len(ix))
    assert np.isclose(w.sum(),len(a))
    assert all(np.isclose(w[a==k].sum(),len(a)/2) for k in set(a))
    mu = np.average(z,axis=0,weights=w)
    sd = np.sqrt(np.average((z-mu)**2,axis=0,weights=w))
    sd[np.ptp(z,axis=0)==0] = 1
    model = LogisticRegression(solver='lbfgs',C=1,max_iter=2000,tol=1e-9)
    model.fit((z-mu)/sd,a,sample_weight=w)
    return model.predict_proba((x[query]-mu)/sd)[:,1]


def score():
    groups = defaultdict(list)
    for r in reference:
        if r['k']=='2':
            pair = tuple(sorted(r['ranked'].split()[:2]))
            groups[r['date'],pair].append(r)
    pure = np.array([len(set(y[block==b]))==1 for b in block])
    for clean in (0,1):
        for (date,(a,b)),batch in sorted(groups.items()):
            q = np.array([pos[int(r['clip'])] for r in batch])
            assert set(q)<=set(np.flatnonzero(day==date))
            past = (day<date)&np.isin(y,[a,b])
            if clean:
                past &= pure
            common = sorted(set(day[past&(y==a)])&set(day[past&(y==b)]))
            train = past&np.isin(day,common)
            assert not set(block[past])&set(block[q])
            pm,pa = direct(train,q),direct(past,q)
            for i,r,m,t in zip(q,batch,pm,pa):
                w = r['winner']
                assert y[i]==r['actual'] and int(r['block'])==block[i]
                assert w==r['ranked'].split()[0]
                yield dict(clean=clean,date=date,clip=r['clip'],block=block[i],pair=a+'-'+b,
                    dates=len(common),shared=' '.join(common),train=int(train.sum()),
                    prior=int(past.sum()),both=int(len(set(y[past]))==2),called=int(r['called']),
                    actual=y[i],rank=int(r['rank']),winner=w,p_match=m,p_prior=t,
                    matched=b if m>.5 else a if m<.5 else w,
                    unrestricted=b if t>.5 else a if t<.5 else w)


def summarize(rows):
    for clean in (0,1):
        data = [r for r in rows if r['clean']==clean]
        counts = Counter(r['block'] for r in data)
        assert len(data)==len(set(r['clip'] for r in data))==144
        for support in ('all','shared','fallback'):
            pool = [r for r in data if support=='all' or (support=='shared')==bool(r['dates'])]
            splits = [('total',pool)]
            for field in ('date','dates','pair','called'):
                for v in sorted(set(r[field] for r in pool)):
                    splits.append((field+'='+str(v),[r for r in pool if r[field]==v]))
                    if field=='date':
                        splits.append(('drop='+v,[r for r in pool if r[field]!=v]))
            for weight in ('clip','component'):
                for split,group in splits:
                    for method in ('matched','unrestricted'):
                        s = Counter()
                        for r in group:
                            rank = r['rank']
                            ok = r[method]==r['actual']
                            flip = r[method]!=r['winner']
                            vals = dict(n=1,first=rank==1,second=rank==2,preserved=rank==1 and ok,
                                lost=rank==1 and not ok,gained=rank==2 and ok,hits=ok,
                                enrolled_misses=rank>0 and not ok,outside=rank>2,
                                switched_outside=rank>2 and flip,new=rank==0,switched_new=rank==0 and flip)
                            for key,v in vals.items():
                                s[key] += v if weight=='clip' else v/counts[r['block']]
                        if (split=='total' or (split.startswith('date') and weight=='clip' and support=='shared' and not clean)) and support!='fallback':
                            print(clean,support,weight,split,method,*[round(x,3) for x in s.values()])
                        yield dict(clean=clean,support=support,weight=weight,split=split,method=method,**s)


if __name__=='__main__':
    data = list(score())
    write('decisions',data)
    print('clean support weight split method n first second preserved lost gained hits enrolled_misses outside switched_outside new switched_new')
    write('summary',list(summarize(data)))
