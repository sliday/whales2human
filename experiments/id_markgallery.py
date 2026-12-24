"""Counterfactual removal of historical nonfinalists."""
import csv
from collections import Counter, defaultdict
from pathlib import Path
import sys
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0,str(Path(sys.argv[2]).resolve()))
from id_runoffmask import x, clip, day, y, block, root, read, score, predict, direct, pos

def write(label,rows):
    with (here/f'id-markgallery-{label}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)

from sklearn.linear_model import LogisticRegression
from statistics import mean
from itertools import product
def fit(train,x):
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
    return model,mu,sd

def evaluate(fitted,gallery,q):
    model,mu,sd = fitted
    z,a,t,b = x[gallery],y[gallery],day[gallery],block[gallery]
    endpoints = list(zip(a,b))
    counts = Counter(endpoints)
    size = np.array([counts[k] for k in endpoints])
    delta = abs(q[:,None,:]-z).reshape(-1,z.shape[1])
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


refs = read(Path(sys.argv[3]),'293bf21a08f655ef091f8a1d86e6f84a66d5083f9edc42bbcc0e37455e72cdec')
folds = defaultdict(list)
for r in refs:
    folds[r['date'],r['omit']].append(r)
keys = ('pair','first','rerank','base','gate')
rows = []
codes = [''.join(v) for v in product('OP',repeat=3)]
for (date,o),batch in sorted(folds.items()):
    past = day<date
    purge = past&~np.isin(block,block[past&(y==o)])
    no_label = past&(y!=o)
    assert set(y[no_label])==set(y[purge])
    fits = {'O':fit(past,x),'P':fit(purge,x)}
    q = np.array([pos[int(r['clip'])] for r in batch])
    out = [{k:r[k] for k in ('date','omit','actual','clip','group')} for r in batch]
    for a,b in product('OP',repeat=2):
        names,scores = evaluate(fits[a],no_label if b=='O' else purge,x[q])
        pairs = defaultdict(list)
        for j,s in enumerate(scores):
            assert len(set(s))==len(s)
            pairs[tuple(sorted(names[np.argsort(-s)[:2]]))].append(j)
        for pair,ix in pairs.items():
            for c,train in [('O',past),('P',purge)]:
                tag = a+b+c
                p = direct(train&np.isin(y,pair),q[ix])
                for j,prob in zip(ix,p):
                    s = scores[j]
                    first = names[s.argmax()]
                    ans = pair[1] if prob>.5 else pair[0] if prob<.5 else first
                    base = first if max(s)>=.8 else ''
                    z = dict(pair='-'.join(pair),first=first,rerank=ans,base=base,
                             gate=base if ans==first else '',top=max(s),p_prior=prob)
                    if tag in ('OOO','PPP'):
                        ref = batch[j]
                        prev = 'base_' if tag=='OOO' else 'purge_'
                        assert all(z[k]==ref[prev+k] for k in keys)
                        for k in ('top','p_prior'):
                            assert abs(float(ref[prev+k])-z[k])<1e-10
                    out[j].update({tag+'_'+k:v for k,v in z.items()})
    rows.extend(out)
assert len(rows)==403
write('edits',rows)
stats = []
main = [r for r in rows if r['group']!='self']
assert len(main)==388
subsets = {'main':main,'all':rows,'self':[r for r in rows if r['group']=='self']}
for field in ('date','actual','omit','group'):
    for val in sorted({r[field] for r in main}):
        for drop in (False,True):
            subsets[('omit_' if drop else 'only_')+field+'_'+val] = [r for r in main if (r[field]==val)!=drop]
for tag,sub in subsets.items():
    for code in codes:
        for rule in keys:
            k = code+'_'+rule
            old = 'OOO_'+rule
            final = 'PPP_'+rule
            per = defaultdict(list)
            for r in sub:
                per[r['clip']].append(int(r[k]!=r[old]))
            stat = dict(subset=tag,code=code,rule=rule,n=len(sub),queries=len(per),
                changes=sum(map(sum,per.values())),affected=sum(any(v) for v in per.values()),
                rate=mean(mean(v) for v in per.values()),
                endpoint_moves=sum(r[old]!=r[final] for r in sub),
                reproduce=sum(r[old]!=r[final]==r[k] for r in sub),
                off_path=sum(r[old]==r[final]!=r[k] for r in sub))
            if rule!='pair':
                wrong = lambda z,f: bool(z[f]) and z[f]!=z['actual']
                stat.update(hits=sum(r[k]==r['actual'] for r in sub),
                            errors=sum(wrong(r,k) for r in sub),
                            refused=sum(not r[k] for r in sub),
                            new=sum(wrong(r,k) and not wrong(r,old) for r in sub),
                            resolved=sum(wrong(r,old) and not wrong(r,k) for r in sub))
            else:
                stat.update(dict.fromkeys(['hits','errors','refused','new','resolved'],''))
            stats.append(stat)
write('summary',stats)
