"""Replay #2221 with historical endpoint exclusions. Fit routines adapted from pcmoffers."""
import csv
from collections import defaultdict
from itertools import combinations
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np

here=Path(__file__).resolve().parent
pairs,exclusive,edges,runoff=map(Path,sys.argv[1:])


def read(path,key):
    if sha256(path.read_bytes()).hexdigest()!=key:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def write(key,records):
    with (here/f'id-pcmpurge-{key}.csv').open('w') as f:
        out=csv.DictWriter(f,fieldnames=list(records[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(records)


rows=read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')
label={int(r['clip']):r['label'] for r in rows}
day={int(r['clip']):r['day'] for r in rows}
block={i:i for i in label}
for r in read(edges,'2a9a0c14138c52f5b766816dad8da01102d04c45bfc88bea74ec0f5bfbd84aae'):
    a,b=block[int(r['a'])],block[int(r['b'])]
    block={k:min(a,b) if v in (a,b) else v for k,v in block.items()}
assert all(len({day[i] for i in block if block[i]==b})==1 for b in set(block.values()))
from collections import Counter
import warnings
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression

warnings.simplefilter('error', ConvergenceWarning)
published=read(runoff.with_name('id-runoffmask-decisions.csv'),'105fc4e594842144f0b58c7ae23d0625a8ad4fc501deb0ab0f6279a58ce0059d')
x=np.array([[float(r[f'x{j}']) for j in range(40)] for r in rows])
clips=np.array(list(label))
names=np.array(list(label.values()),int)
dates=np.array([day[i] for i in clips])
blocks=np.array([block[i] for i in clips])


def fitted(z,target,w):
    mu=np.average(z,axis=0,weights=w)
    sd=np.sqrt(np.average((z-mu)**2,axis=0,weights=w))
    sd[np.ptp(z,axis=0)==0]=1
    model=LogisticRegression(C=1,max_iter=2000,tol=1e-9)
    model.fit((z-mu)/sd,target,sample_weight=w)
    return lambda v:model.predict_proba((v-mu)/sd)[:,1]


def affinities(train,q):
    a,d,b,z=names[train],dates[train],blocks[train],x[train]
    i,j=np.triu_indices(len(z),1)
    keep=d[i]!=d[j]
    i,j=i[keep],j[keep]
    same=a[i]==a[j]
    counts=Counter(zip(a,b))
    size=np.array([counts[k] for k in zip(a,b)])
    raw=1./(size[i]*size[j])
    code=np.unique(a,return_inverse=True)[1]
    cell=np.minimum(code[i],code[j])*len(z)+np.maximum(code[i],code[j])
    w=raw/np.bincount(cell,weights=raw)[cell]
    for s in (True,False):
        w[same==s]*=len(z)/(2*w[same==s].sum())
    predict=fitted(abs(z[i]-z[j]),same,w)
    return predict(abs(x[q,None,:]-z).reshape(-1,40)).reshape(len(q),len(z))


def direct(train,q):
    a,d,b,z=names[train],dates[train],blocks[train],x[train]
    cell=Counter(zip(a,b))
    w=np.array([len(z)/(2*len(set(d[a==k]))*len(set(b[(a==k)&(d==t)]))*cell[k,g])
                for k,t,g in zip(a,d,b)])
    return fitted(z,a,w)(x[q])


links=read(pairs,'8a00f12e463bc9f22089f7d484720b13343876d5cd931ee48876ea230f430f34')
audit=read(exclusive,'100207dd8d47a009dc08f90d6cf31a5f609c89acf20f3b4ced44ad2e184c1295')
exclude={}
for k,key,field,value in [(26,'low','status','optional_drop'),(34,'high','implicated','1')]:
    ids=[int(r[f]) for r in links if r['limit']=='0' and int(r[key])>0 for f in ('i','j')]
    exclude[k]=set(ids)
    assert len(ids)==len(exclude[k])==k
    assert exclude[k]=={int(r['clip']) for r in audit if r['mode']=='tied' and r[field]==value}
assert exclude[26]<=exclude[34]


def predict(train,gallery,q):
    # Gallery clips are a subset of training in all three arms.
    assert not (gallery & ~train).any()
    a,d,b=names[gallery],dates[gallery],blocks[gallery]
    pool=np.unique(a)
    assert len(pool)>=2 and any(len(set(d[a==n]))>=2 for n in pool)
    prob=affinities(train,q)[:,gallery[train]]
    counts=Counter(zip(a,b))
    w=np.array([1/counts[k] for k in zip(a,b)])
    scores=[]
    for n in pool:
        daily=[]
        for t in sorted(set(d[a==n])):
            cell=(a==n)&(d==t)
            daily.append(np.average(prob[:,cell],axis=1,weights=w[cell]))
        scores.append(np.mean(daily,axis=0))
    ranked=np.array(scores).T
    order=np.argsort(-ranked,axis=1,kind='stable')
    first,second=pool[order[:,:2]].T
    top=ranked.max(axis=1)
    gap=top-np.sort(ranked,axis=1)[:,-2]
    p=np.full(len(q),np.nan)
    for u,v in combinations(pool,2):
        take=(np.minimum(first,second)==u)&(np.maximum(first,second)==v)
        if take.any():
            p[take]=direct(train&np.isin(names,[u,v]),q[take])
    assert np.isfinite(p).all()
    for a,b,s,g,t in zip(first,second,top,gap,p):
        win=max(a,b) if t>.5 else min(a,b) if t<.5 else a
        base=str(a) if s>=.8 and g>0 else ''
        yield dict(first=str(a),second=str(b),rerank=str(win),base=base,
                   gate=base if a==win else '',top=s,gap=g,p_prior=t)


rules=('first','rerank','base','gate')
folds=defaultdict(list)
for r in published:
    folds[r['date'],r['omit']].append(r)
decisions=[]
history=[]
for (date,omit),batch in sorted(folds.items()):
    past=dates<date
    train=past & ~np.isin(blocks,blocks[past & (names==int(omit if omit!='none' else 0))])
    q=np.array([np.flatnonzero(clips==int(r['clip'])).item() for r in batch])
    assert (dates[q]==date).all()
    intact=list(predict(train,train,q))
    for j,r,z in zip(q,batch,intact):
        assert str(names[j])==r['actual']
        assert all(z[f]==r[f] for f in rules)
        assert all(abs(z[f]-float(r[f]))<1e-12 for f in ('top','gap','p_prior'))
    for k,ids in exclude.items():
        keep=train & ~np.isin(clips,list(ids))
        for n in np.unique(names[train]):
            a,b=train&(names==n),keep&(names==n)
            history.append(dict(date=date,omit=omit,k=k,label=n,original=a.sum(),kept=b.sum(),
                                days=len(set(dates[a])),kept_days=len(set(dates[b]))))
        for arm,fit in [('gallery',train),('refit',keep)]:
            for j,r,z in zip(q,batch,predict(fit,keep,q)):
                status='lost' if r['status']=='known' and names[j] not in names[keep] else r['status']
                out=dict(date=date,omit=omit,k=k,arm=arm,clip=clips[j],actual=r['actual'],
                         status=status,withheld=int(clips[j] in ids),common=int(clips[j] not in exclude[34]))
                out.update({'old_'+key:r[key] for key in rules})
                decisions.append(dict(**out,**z))
assert len(decisions)==4*449
write('history',history)
write('decisions',decisions)

groups=defaultdict(list)
for r in decisions:
    scopes=['all','date='+r['date'],'id='+r['actual']]
    scopes+=['drop='+d for d in sorted(set(d for d,o in folds)) if d!=r['date']]
    for panel,include in [('fixed',True),('retained',not r['withheld']),('common',r['common'])]:
        if include:
            for scope in scopes:
                groups[int(r['omit']!='none'),r['k'],r['arm'],panel,scope].append(r)
stats=[]
for (masked,k,arm,panel,scope),g in sorted(groups.items()):
    for rule in rules:
        old='old_'+rule
        s=dict(masked=masked,k=k,arm=arm,panel=panel,scope=scope,rule=rule,n=len(g),
               flagged=sum(r['withheld'] for r in g),lost=sum(r['status']=='lost' for r in g))
        for prefix,key in [("old_",old),("",rule)]:
            s[prefix+'hits']=sum(r[key]==r['actual'] for r in g)
            s[prefix+'abstain']=sum(not r[key] for r in g)
            for status in ('known','natural','hidden','lost'):
                s[prefix+'wrong_'+status]=sum(bool(r[key]) and r[key]!=r['actual'] and r['status']==status for r in g)
        s['withdrawn']=sum(bool(r[old]) and not r[rule] for r in g)
        s['added']=sum(bool(r[rule]) and not r[old] for r in g)
        s['renamed']=sum(bool(r[rule] and r[old]) and r[rule]!=r[old] for r in g)
        stats.append(s)
write('summary',stats)
