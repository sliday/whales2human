"""T-2217. Chronological training-day votes against the original gallery."""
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
def predict(train,q,gallery):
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
    z,t,a,b = x[gallery],day[gallery],y[gallery],block[gallery]
    endpoints = list(zip(a,b))
    count = Counter(endpoints)
    size = np.array([count[k] for k in endpoints])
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


def write(name,rows):
    with (here/f'id-refitconsensus-{name}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def positives(mask):
    return {k for k in set(y[mask]) if len(set(day[mask&(y==k)]))>=2}


def run():
    folds = defaultdict(list)
    for r in reference:
        folds[r['date'],r['omit']].append(r)
    old = read(root/'id-cohortnorm-forward.csv','902dff05155d9d0c945e874ad78899c8eaf33c537af630331b08bd76ca237e33')
    lookup = {(r['date'],r['omit'],r['clip']):r for r in old}
    details,decisions,ties = [],[],Counter()
    for (date,omit),rows in sorted(folds.items()):
        q = np.array([pos[int(r['clip'])] for r in rows])
        assert set(q)==set(np.flatnonzero(day==date))
        past = day<date
        g = past & ~np.isin(block,block[past & (y==omit)])
        assert omit not in y[g]
        top,w,gap = predict(g,q,g)
        orig = set(np.flatnonzero((top>=.8)&(gap>0)))
        unique = set(np.flatnonzero(gap>0))
        votes = []
        for u in sorted(set(day[g])):
            left = g&(day!=u)
            p = positives(left)
            n = len(set(y[left]))
            valid = bool(p) and n>=2
            if valid:
                _,win,diff = predict(left,q,g)
                match = (win==w)&(diff>0)&(gap>0)
                votes.append((len(p),match))
            for j,i in enumerate(q):
                details.append(dict(date=date,omit=omit,clip=clip[i],removed=u,
                    names=n,positive_names=len(p),valid=int(valid),
                    lost_positive=int(w[j] in positives(g) and w[j] not in p),
                    refit=win[j] if valid and diff[j]>0 else '',
                    agree=int(match[j]) if valid else ''))
        for minimum in (1,2):
            valid = [a for m,a in votes if m>=minimum]
            count = len(valid)
            yes = sum(valid,np.zeros(len(q),dtype=int))

            def choose(pool,n,method):
                def key(i):
                    if method=='votes':
                        return (-yes[i],-top[i])
                    return (-top[i] if method=='score' else -gap[i],)
                ordered = sorted(pool,key=lambda i:(key(i),clip[q[i]]))
                if 0<n<len(ordered):
                    a,b = key(ordered[n-1]),key(ordered[n])
                    ties[minimum,method,'first'] += int(a[0]==b[0])
                    ties[minimum,method,'full'] += int(a==b)
                return set(ordered[:n])

            gate = {j for j in orig if count>=2 and yes[j]==count}
            selected = dict(base=orig,gate=gate)
            for key in ('score','gap'):
                selected['gate_'+key] = choose(orig,len(gate),key)
                selected['rank_'+key] = choose(unique,len(orig),key)
            selected['rank_votes'] = choose(unique,len(orig),'votes') if count>=2 else set()
            for j,r in enumerate(rows):
                status = 'known' if y[q[j]] in y[g] else ('hidden' if y[q[j]]==omit else 'natural')
                assert status==r['status'] and y[q[j]]==r['actual'] and int(r['block'])==block[q[j]]
                old = lookup[date,omit,r['clip']]
                assert abs(float(old['top'])-top[j])<1e-12 and abs(float(old['gap'])-gap[j])<1e-12
                out = {k:w[j] if j in ids else '' for k,ids in selected.items()}
                assert out['base']==r['fixed']==old['raw']==out['rank_score']
                assert out['rank_gap']==old['margin']
                decisions.append(dict(date=date,omit=omit,clip=r['clip'],actual=r['actual'],
                    status=status,minimum=minimum,days=len(set(day[g])),valid=count,agree=yes[j],
                    top=top[j],gap=gap[j],winner=w[j] if j in unique else '',**out))
    assert len(decisions)==2*len(lookup)
    print('Cutoff ties',sorted(ties.items()))
    write('votes',details)
    write('decisions',decisions)
    return decisions


def summarize(rows):
    results = []
    for minimum in (1,2):
        for mask in (False,True):
            subset = [r for r in rows if r['minimum']==minimum and (r['omit']!='none')==mask]
            for part in ('supported','unsupported'):
                pool = [r for r in subset if (r['valid']>=2)==(part=='supported')]
                dates = sorted(set(r['date'] for r in pool))
                splits = [('all',pool)]
                for d in dates:
                    splits.append((d,[r for r in pool if r['date']==d]))
                    if len(dates)>1:
                        splits.append(('drop'+d,[r for r in pool if r['date']!=d]))
                for split,s in splits:
                    den = Counter(r['status'] for r in s)
                    for key in ('base','gate','gate_score','gate_gap','rank_votes','rank_score','rank_gap'):
                        if part=='unsupported' and key not in ('base','gate'):
                            continue
                        accepted = [r for r in s if r[key]]
                        a = Counter(r['status'] for r in accepted)
                        h = sum(r[key]==r['actual'] for r in accepted)
                        ref = 'rank_votes' if key.startswith('rank') else 'gate'
                        out = dict(minimum=minimum,masked=int(mask),support=part,split=split,
                            rule=key,known=den['known'],hidden=den['hidden'],natural=den['natural'],
                            hits=h,wrong=a['known']-h,hidden_issues=a['hidden'],natural_issues=a['natural'],
                            withheld=len(s)-len(accepted),changed=sum(r[key]!=r[ref] for r in s),
                            precision=h/len(accepted) if accepted else '',
                            known_precision=h/a['known'] if a['known'] else '',
                            coverage=h/den['known'] if den['known'] else '')
                        results.append(out)
                        if split=='all':
                            print(*list(out.values())[:13])
    write('summary',results)


if __name__=='__main__':
    summarize(run())
