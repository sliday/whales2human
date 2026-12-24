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
    with (here/f'id-marktrace-{key}.csv').open('w') as f:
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
def direct(train,query,x):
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
    return model,mu,sd,train,a,t,size

def evaluate(fitted,gallery,q):
    model,mu,sd,train,a,t,size = fitted
    z = gallery[train]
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


refs = read(Path(sys.argv[5]),'16d66b34c70169e9ad2053616cb906abaee3b63d033616b4e80440a0c74b3b24')
lookup = {(r['scope'],int(r['clip'])):r for r in refs if r['omit']=='none' and
          (r['scope']=='original' or (r['scope']=='history' and r['feature']=='curve'))}
original = x.copy()
averaged = x.copy()
averaged[:,9:39] = np.stack([np.mean(variants[i],axis=0)[9:39] for i in clip])
amb = np.array([len(variants[i])>1 for i in clip])
focus = {186,188,189,196,228}
assert len(lookup)==288 and sum(amb)==64
batches = defaultdict(list)
for r in published:
    if r['omit']=='none':
        batches[r['date']].append(pos[int(r['clip'])])

def classify(fitted, gallery, direct_history):
    roster,scores = evaluate(fitted,gallery,q)
    groups = defaultdict(list)
    for j,s in enumerate(scores):
        assert len(set(s))==len(s)
        pair = tuple(sorted(roster[np.argsort(-s)[:2]]))
        groups[pair].append(j)
    out = {}
    for pair,jj in groups.items():
        p = direct(train&np.isin(y,pair),q[jj],direct_history)
        for j,prob in zip(jj,p):
            i = indices[j]
            s = scores[j]
            first = roster[s.argmax()]
            rerank = pair[1] if prob>.5 else pair[0] if prob<.5 else first
            gate = first if rerank==first and max(s)>=.8 else ''
            out[clip[i]] = dict(first=first,pair='-'.join(pair),rerank=rerank,gate=gate,top=max(s))
    return out

details = []
summaries = []
for d,indices in sorted(batches.items()):
    train = day<d
    q = original[indices]
    for direction,base,other,scope in [('insert',original,averaged,'original'),('restore',averaged,original,'history')]:
        frozen = fit(train,base)
        before = classify(frozen,base,base)
        for i,z in before.items():
            prior = lookup[scope,i]
            assert all(prior[k]==z[k] for k in ('first','pair','rerank','gate'))
            assert abs(float(prior['top'])-z['top'])<1e-10
        acc = {}
        for j in [None]+list(np.flatnonzero(train&amb)):
            changed = base.copy()
            if j is None:
                changed[train] = other[train]
            else:
                changed[j] = other[j]
            refitted = fit(train,changed)
            for stage,model,gallery,dr in [
                ('fit',refitted,base,base),('gallery',frozen,changed,base),
                ('both',refitted,changed,base),('full',refitted,changed,changed)]:
                after = classify(model,gallery,dr)
                for i,z in after.items():
                    a = before[i]
                    truth = y[pos[i]]
                    wrong = bool(z['gate']) and z['gate']!=truth
                    old_wrong = bool(a['gate']) and a['gate']!=truth
                    intended = lookup['history',i]['gate']
                    flip = (z['gate']==intended if direction=='insert' else z['gate']!=intended)
                    if j is None and stage=='full':
                        target = lookup['original' if direction=='restore' else 'history',i]
                        assert all(target[k]==z[k] for k in ('first','pair','rerank','gate'))
                        assert abs(float(target['top'])-z['top'])<1e-10
                    tag = (stage,i,j is None)
                    if tag not in acc:
                        acc[tag] = Counter()
                    acc[tag].update(dict(n=1,focal_change=int(i in focus and flip),
                        new_error=int(wrong and not old_wrong),removed_error=int(old_wrong and not wrong),
                        gained=int(a['gate']!=truth==z['gate']),lost=int(a['gate']==truth!=z['gate']),
                        refused=int(not z['gate']),leader=int(a['first']!=z['first']),
                        direct=int(a['rerank']!=z['rerank']),pair=int(a['pair']!=z['pair']),
                        gate=int(a['gate']!=z['gate'])))
                    if j is None or any(a[k]!=z[k] for k in ('gate','rerank','first')) or i in focus:
                        details.append(dict(date=d,direction=direction,stage=stage,query=i,actual=truth,
                            edit='all' if j is None else clip[j],label='' if j is None else y[j],
                            old_gate=a['gate'],old_first=a['first'],old_top=a['top'],old_rerank=a['rerank'],
                            focal_change=int(i in focus and flip),**z))
        for (stage,i,all_edits),counts in acc.items():
            summaries.append(dict(date=d,direction=direction,stage=stage,query=i,actual=y[pos[i]],
                focal=int(i in focus),all_edits=int(all_edits),prior_gate=before[i]['gate'],**counts))
    print(d,len(indices),sum(train&amb),flush=True)
write('changes',details)
write('queries',summaries)
print('stage direction whole 186 188 189 196 228 other_trials new_error removed_error gained lost gate leader direct (queries/scenarios)')
for stage in ('fit','gallery','both','full'):
    for directn in ('insert','restore'):
        a = [r for r in summaries if r['direction']==directn and r['stage']==stage]
        for full in (0,1):
            b = [r for r in a if r['all_edits']==full and not r['focal']]
            f = {r['query']:r['focal_change'] for r in a if r['all_edits']==full and r['focal']}
            print(stage,directn,full,*[f[i] for i in sorted(focus)],sum(r['n'] for r in b),
                  *[str(sum(bool(r[k]) for r in b))+'/'+str(sum(r[k] for r in b))
                    for k in ('new_error','removed_error','gained','lost','gate','leader','direct')])
    for i in sorted(focus):
        a,b = [{r['edit'] for r in details if r['direction']==v and r['stage']==stage and r['query']==i
                and r['focal_change'] and r['edit']!='all'} for v in ('insert','restore')]
        print(stage,i,'common',','.join(map(str,sorted(a&b))) or 'none')
