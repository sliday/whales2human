"""Equal distinct-set averaging. Features and #2221 fits from markstress 4744f3508."""
from collections import Counter, defaultdict
from pathlib import Path
from hashlib import sha256
import csv
import sys
import warnings
import wave
import numpy as np
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from scipy.sparse.csgraph import connected_components

warnings.simplefilter('error',ConvergenceWarning)
here = Path(__file__).resolve().parent
raw,sets,edges,runoff = map(Path,sys.argv[1:5])


def read(path,sha):
    if sha256(path.read_bytes()).hexdigest()!=sha:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-markfactor-{key}.csv').open('w') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


published = read(runoff/'id-runoffmask-decisions.csv','105fc4e594842144f0b58c7ae23d0625a8ad4fc501deb0ab0f6279a58ce0059d')
rows = read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')
clip = np.array([int(r['clip']) for r in rows])
day,y = (np.array([r[k] for r in rows]) for k in ('day','label'))
x = np.array([[float(r[f'x{j}']) for j in range(40)] for r in rows])
pos = {c:i for i,c in enumerate(clip)}
adj = np.zeros((len(clip),len(clip)),dtype=int)
for r in read(edges,'2a9a0c14138c52f5b766816dad8da01102d04c45bfc88bea74ec0f5bfbd84aae'):
    adj[pos[int(r['a'])],pos[int(r['b'])]]=1
n,component = connected_components(adj,directed=False)
block = np.array([clip[component==c].min() for c in component])
lags = np.arange(89,221)
starts = np.flatnonzero(np.diff(lags*10000//44100,prepend=-1))


def features(i,times):
    with wave.open(str(raw/'S07'/f'{i}.wav')) as w:
        assert (w.getframerate(),w.getnchannels(),w.getsampwidth())==(44100,1,2)
        pcm = np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(float)
    gaps = np.diff(times)
    curves = []
    for t in times:
        a = pcm[t-88:t+353]
        v = a-a.mean()
        c = np.correlate(v,v,'full')[440:]
        curves.append(abs(c[lags])/c[0] if c[0] else np.zeros(len(lags)))
    mean = np.mean(curves,axis=0)
    return np.r_[np.pad(gaps/gaps.sum(),(0,9-len(gaps))),np.maximum.reduceat(mean,starts),lags[mean.argmax()]]


variants = defaultdict(list)
seen = set()
for row in read(sets,'b549866f27807613b126f7af78eb258afbb83232ff4ac841ba0be1724c1f34da'):
    i = int(row['clip'])
    key = i,row['samples']
    assert key not in seen
    seen.add(key)
    z = features(i,list(map(int,row['samples'].split('|'))))
    assert int(row['chosen'])==int(not variants[i]) and z[-1]==int(row['lag'])
    if not variants[i]:
        np.testing.assert_allclose(z,x[pos[i]],atol=1e-12,rtol=0)
    variants[i].append(z)
assert set(variants)==set(pos)


# Training and weights as in id_runoff and id_runoffmask from #2221.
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
    return model.predict_proba((query-mu)/sd)[:,1]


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


folds = defaultdict(list)
for r in published:
    folds[r['date'],r['omit']].append(r)
keys = ['first','rerank','base','gate']
def evaluate(query,feature,scope):
    for (date,omit),batch in sorted(folds.items()):
        past = day<date
        train = past&~np.isin(block,block[past&(y==omit)])
        queries = []
        for r in batch:
            i = int(r['clip'])
            queries.append((r,0,query[pos[i]]))
        z = np.stack([q[-1] for q in queries])
        names,ratings = predict(train,z)
        by_pair = defaultdict(list)
        for k,s in enumerate(ratings):
            assert len(set(s))==len(s)
            by_pair[tuple(sorted(names[np.argsort(-s)[:2]]))].append(k)
        for (a,b),ix in sorted(by_pair.items()):
            ps = direct(train&np.isin(y,[a,b]),z[ix])
            for k,p in zip(ix,ps):
                r,j,_ = queries[k]
                i = int(r['clip'])
                assert date==day[pos[i]] and r['actual']==y[pos[i]]
                s = ratings[k]
                first = names[s.argmax()]
                rerank = b if p>.5 else a if p<.5 else first
                base = first if max(s)>=.8 else ''
                out = dict(date=date,omit=omit,clip=i,actual=r['actual'],status=r['status'],
                           count=len(variants[i]),feature=feature,scope=scope,pair=a+'-'+b,top=max(s),p_prior=p,
                           first=first,rerank=rerank,base=base,gate=base if rerank==first else '')
                if scope=='original':
                    assert all(r[key]==out[key] for key in keys+['pair'])
                    assert all(abs(float(r[k])-out[k])<1e-10 for k in ('top','p_prior'))
                for key in keys:
                    out['old_'+key] = r[key]
                yield out

def key(r):
    return r['date'], r['omit'], int(r['clip'])
ref = {key(r):r for r in read(Path(sys.argv[5]),'d51dd6f13929e95a100fb325dde62c3438fba2ebae07806b54e11e8075eeba06')}
original = x.copy()
average = np.stack([np.mean(variants[i],axis=0) for i in clip])
old = {key(r):r for r in evaluate(original,'none','original')}
assert old.keys()==ref.keys() and len(old)==449

def transition(r,o,k):
    wrong = r[k] and r[k]!=r['actual']
    prev = o[k] and o[k]!=o['actual']
    if wrong and prev:
        return 'persistent' if o[k]==r[k] else 'switch'
    if prev:
        return 'resolved'
    if not wrong:
        return 'none'
    if o['first']!=r['first']:
        return 'leader'
    if o['top']<.8:
        return 'cross'
    assert k=='gate' and not o['gate']
    return 'agreement'

def summarize(batch,tag):
    z = dict(stratum=tag,n=len(batch))
    for k in ('rerank','base','gate'):
        z[k+'_hits'] = sum(r[k]==r['actual'] for r in batch)
        z[k+'_errors'] = sum(bool(r[k]) and r[k]!=r['actual'] for r in batch)
        z[k+'_refusals'] = sum(not r[k] for r in batch)
        z[k+'_lost'] = sum(r['old_'+k]==r['actual']!=r[k] for r in batch)
        z[k+'_gained'] = sum(r['old_'+k]!=r['actual']==r[k] for r in batch)
        if k!='rerank':
            c = Counter(r[k+'_change'] for r in batch)
            for reason in ('leader','cross','agreement','persistent','switch','resolved'):
                z[k+'_'+reason] = c[reason]
            for status in ('known','natural','hidden'):
                z[k+'_wrong_'+status] = sum(r['status']==status and bool(r[k]) and r[k]!=r['actual'] for r in batch)
    z['pair_changes'] = sum(r['pair']!=r['old_pair'] for r in batch)
    z['leader_changes'] = sum(r['first']!=r['old_first'] for r in batch)
    return z

decisions,stats = [],[]
for feature,sl in [('none',slice(0)),('gaps',slice(9)),('curve',slice(9,39)),('lag',slice(39,40)),('all',slice(40))]:
    variant = original.copy()
    variant[:,sl] = average[:,sl]
    for scope in (['original'] if feature=='none' else ['history','query','both']):
        x = variant if scope in ('history','both') else original
        query = variant if scope in ('query','both') else original
        rows = list(evaluate(query,feature,scope))
        for r in rows:
            o = old[key(r)]
            if feature=='all' and scope=='both':
                f = ref[key(r)]
                assert all(r[k]==f[k] for k in keys+['pair'])
                assert all(abs(float(f[k])-r[k])<1e-10 for k in ('top','p_prior'))
            r.update(old_top=o['top'],old_pair=o['pair'],delta=r['top']-o['top'],
                     base_change=transition(r,o,'base'),gate_change=transition(r,o,'gate'))
            if r['count']==1 and scope=='query':
                assert all(r[k]==o[k] for k in keys)
        decisions.extend(rows)
        for mask in (False,True):
            a = [r for r in rows if (r['omit']!='none')==mask]
            subsets = {'all':a,'unique':[r for r in a if r['count']==1]}
            for field in ('date','actual','omit'):
                for val in sorted({r[field] for r in a}):
                    for drop in (False,True):
                        subsets[('omit_' if drop else 'only_')+field+'_'+val] = [r for r in a if (r[field]==val)!=drop]
            for tag,sub in subsets.items():
                z = summarize(sub,tag)
                if tag=='all':
                    print(int(mask),feature,scope,*[z[k] for k in ('rerank_hits','base_errors','gate_errors','gate_leader','gate_cross','gate_agreement','gate_resolved')])
                stats.append(dict(mask=int(mask),feature=feature,scope=scope,**z))
write('decisions',decisions)
write('summary',stats)
