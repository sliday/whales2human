"""Fixed historical subsampling with a common retrospective verifier."""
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
    by = {k:{} for k in ('full','component','single')}
    for k in names:
        for u in sorted(set(t[a==k])):
            take = np.flatnonzero((a==k)&(t==u))
            ids = sorted(take,key=lambda i:int(clip[train][i]))
            first = list({b[v]:v for v in reversed(ids)}.values())
            by['full'][k,u] = np.average(prob[:,take],weights=1./size[take],axis=1)
            by['component'][k,u] = np.mean(prob[:,first],axis=1)
            by['single'][k,u] = prob[:,ids[0]]
            cells.append(dict(day=day[q[0]],omit=omit,label=k,past=u,clips=len(ids),
                              blocks=len(first),single=clip[train][ids[0]],
                              representatives=' '.join(str(clip[train][i]) for i in sorted(first))))
    return by


def evaluate(by,j):
    def leader(removed):
        scores = {k:float(np.mean([v[j] for (z,t),v in by.items() if z==k and t!=removed]))
                  for k in sorted({z for z,t in by if t!=removed})}
        if len(scores)<2:
            return '',0.,0.
        top,second = sorted(scores.values(),reverse=True)[:2]
        return (max(scores,key=scores.get) if top>=.8 and top>second else '',top,top-second)
    base,score,gap = leader(None)
    veto = base if base and all(leader(t)[0]==base for t in {u for k,u in by}) else ''
    return base,veto,score,gap


def equalize(rows,keys,target):
    n = min(sum(bool(r[k]) for r in rows) for k in keys)
    for k in keys:
        gap = k.split('_')[0]+'_gap'
        scores = sorted([r[gap] for r in rows if r[k]],reverse=True)
        cutoff = scores[n-1] if n else float('inf')
        frac = (n-sum(s>cutoff for s in scores))/scores.count(cutoff) if n else 0
        for r in rows:
            r[target+'_'+k] = int(bool(r[k]))*(1 if r[gap]>cutoff else frac if r[gap]==cutoff else 0)
        assert abs(sum(r[target+'_'+k] for r in rows)-n)<1e-8


def trial(d,omit,q,train):
    scores = predict(train,q)
    output = []
    for j,i in enumerate(q):
        old = ref[d,omit,clip[i]]
        r = dict(day=d,omit=omit,clip=clip[i],actual=y[i],status=old['status'])
        for mode,by in scores.items():
            value = evaluate(by,j)
            for attr,item in zip(('base','veto','score','gap'),value):
                r[mode+'_'+attr] = item
        check = frozen_jack[d,omit,clip[i]]
        assert r['full_base']==old['fixed']==check['winner']
        assert r['full_veto']==(check['winner'] if int(check['kept']) else '')
        assert abs(r['full_gap']-float(check['gap']))<1e-8
        output.append(r)
    equalize(output,[k+'_base' for k in scores],'raw')
    equalize(output,['full_base']+[k+'_veto' for k in scores],'stable')
    return output


def summarize(rows):
    for schedule in ('natural','masks'):
        part = [r for r in rows if (r['omit']=='none')==(schedule=='natural')]
        for d in ['all']+sorted(set(r['day'] for r in part)):
            sub = [r for r in part if r['day']==d or d=='all']
            for volume in ('original','raw','stable'):
                for mode in ('full','component','single'):
                    for policy in ('base','veto'):
                        k = mode+'_'+policy
                        if volume!='original' and volume+'_'+k not in rows[0]:
                            continue
                        counts = Counter(dict.fromkeys(('hit','wrong','hidden','natural',
                            'hit5703','false5703','lost','added'),0))
                        for r in sub:
                            p = r[k]
                            w = int(bool(p)) if volume=='original' else r[volume+'_'+k]
                            if volume=='original':
                                orig = r['full_'+policy]
                                counts['lost']+=int(orig==r['actual'] and p!=orig)
                                counts['added']+=int(p==r['actual'] and p!=orig)
                            if not w:
                                continue
                            good = p==r['actual']
                            counts['hit' if good else 'wrong' if r['status']=='known' else r['status']]+=w
                            if p=='5703':
                                counts['hit5703' if good else 'false5703']+=w
                        if volume!='original':
                            counts['lost']=counts['added']=''
                        yield dict(schedule=schedule,day=d,volume=volume,rule=k,n=len(sub),
                                   issues=sum(counts[k] for k in ('hit','wrong','hidden','natural')),**counts)


def write(key,rows):
    with (here/f'id-galleryrare-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


jack = Path(sys.argv[2]) if len(sys.argv)>2 else here/'id-galleryjack-decisions.csv'
frozen_jack = {(r['day'],r['omit'],int(r['clip'])):r for r in
               read(jack,'94ca34d2e7fd86ca92b091004edc9e13f065d01d19240ac789c7c9a5fd3fff3f')}
cells,records = [],[]
for d in sorted(set(day)):
    past = day<d
    q = np.flatnonzero(day==d)
    for omit in ['none']+sorted(set(y[q])&set(y[past])):
        train = past & ~np.isin(block,block[past & (y==omit)])
        if usable(train):
            records.extend(trial(d,omit,q,train))
assert len(records)==len(ref)==449
write('cells',cells)
write('decisions',records)
write('summary',list(summarize(records)))
