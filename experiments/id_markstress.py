"""Replay #2221 with tied cut centers at evaluation time only."""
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
raw,sets,edges,runoff = map(Path,sys.argv[1:])


def read(path,sha):
    if sha256(path.read_bytes()).hexdigest()!=sha:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-markstress-{key}.csv').open('w') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


published = read(runoff/'id-runoffmask-decisions.csv','105fc4e594842144f0b58c7ae23d0625a8ad4fc501deb0ab0f6279a58ce0059d')
main = {int(r['clip']):r for r in read(runoff/'id-runoff-decisions.csv','d7a42fa3acda17d6bb94c976885cb2fb005925cf87b3cc3b47866630e8abd775') if r['clean']=='0'}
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
for row in read(sets,'b549866f27807613b126f7af78eb258afbb83232ff4ac841ba0be1724c1f34da'):
    i = int(row['clip'])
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
all_rows = []
for (date,omit),batch in sorted(folds.items()):
    past = day<date
    train = past&~np.isin(block,block[past&(y==omit)])
    query = [(r,int(r['clip']),j,v) for r in batch for j,v in enumerate(variants[int(r['clip'])])]
    z = np.stack([q[-1] for q in query])
    names,ratings = predict(train,z)
    by_pair = defaultdict(list)
    for k,s in enumerate(ratings):
        assert len(set(s))==len(s)
        a,b = names[np.argsort(-s)[:2]]
        by_pair[tuple(sorted((a,b)))].append(k)
    for (a,b),ix in sorted(by_pair.items()):
        selected = train&np.isin(y,[a,b])
        common = set(day[selected&(y==a)])&set(day[selected&(y==b)])
        p = direct(selected,z[ix])
        pm = direct(selected&np.isin(day,list(common)),z[ix]) if omit=='none' else [None]*len(ix)
        for k,rp,mp in zip(ix,p,pm):
            r,i,j,_ = query[k]
            assert date==day[pos[i]] and r['actual']==y[pos[i]]
            s = ratings[k]
            top,second = sorted(s,reverse=True)[:2]
            first = names[s.argmax()]
            def assign(t):
                return b if t>.5 else a if t<.5 else first
            rerank = assign(rp)
            base = first if top>=.8 else ''
            status = 'known' if r['actual'] in names else 'hidden' if r['actual']==omit else 'natural'
            d = dict(date=date,omit=omit,clip=i,variant=j,actual=r['actual'],status=status,
                     pair=a+'-'+b,top=top,gap=top-second,first=first,base=base,
                     p_prior=rp,rerank=rerank,replace=rerank if base else '',
                     gate=base if rerank==first else '',matched=assign(mp) if mp is not None else '')
            if j==0:
                for key in ('status','pair','first','base','rerank','replace','gate'):
                    assert r[key]==d[key],(key,r,d)
                for key in ('top','gap','p_prior'):
                    assert abs(float(r[key])-d[key])<1e-10
                if mp is not None:
                    assert abs(float(main[i]['p_match'])-mp)<1e-10
                    assert main[i]['matched']==d['matched'] and main[i]['unrestricted']==rerank
                    assert main[i]['winner']==first and bool(base)==bool(int(main[i]['called']))
            all_rows.append(d)
write('variants',all_rows)
print('original, all options',len(published),len(all_rows))
by_query = defaultdict(list)
for r in all_rows:
    by_query[r['omit'],r['clip']].append(r)
queries = []
methods = ['first','rerank','base','replace','gate','matched']
for key,group in sorted(by_query.items()):
    group.sort(key=lambda r:r['variant'])
    r = group[0]
    assert [v['variant'] for v in group]==list(range(len(variants[r['clip']])))
    d = {k:r[k] for k in ('date','omit','clip','actual','status')}
    d.update(options=len(group),top_min=min(v['top'] for v in group),top_max=max(v['top'] for v in group),
             pair_change=int(len({v['pair'] for v in group})>1),switch=int(len({bool(v['base']) for v in group})>1))
    for k in methods:
        options = sorted({v[k] for v in group})
        d[k+'_orig']=r[k]
        d[k+'_options']='|'.join(t or '-' for t in options)
    queries.append(d)
write('queries',queries)
summary = []
for masked in (False,True):
    group = [r for r in queries if (r['omit']!='none')==masked]
    splits = [('all',group)]
    for field in ('date','actual','status','omit'):
        for k in sorted({r[field] for r in group}):
            splits.append((field+'='+k,[r for r in group if r[field]==k]))
            if field=='date':
                splits.append(('drop='+k,[r for r in group if r[field]!=k]))
    print('masked',masked,'queries, ambiguous, pair changes, .80 switches',len(group),
          sum(r['options']>1 for r in group),sum(r['pair_change'] for r in group),sum(r['switch'] for r in group))
    print('method changed guaranteed/possible hit guaranteed/possible wrong original / unanimous / single-set (hit,known-error,absent-error,abstain)')
    for split,pool in splits:
        for k in methods:
            if masked and k=='matched':
                continue
            c = Counter()
            for r in pool:
                options = r[k+'_options'].split('|')
                c['ambiguous']+=int(r['options']>1)
                c['pair']+=r['pair_change']
                c['switch']+=r['switch']
                c['changed']+=int(len(options)>1)
                def outcome(v):
                    if v in ('-',''):
                        return 'abstain'
                    if v==r['actual']:
                        return 'hit'
                    return 'known' if r['status']=='known' else 'absent'
                events = {outcome(v) for v in options}
                c['always_hit']+=int(events=={'hit'})
                c['ever_hit']+=int('hit' in events)
                c['always_wrong']+=int(events<={'known','absent'})
                c['ever_wrong']+=int(bool(events&{'known','absent'}))
                orig = r[k+'_orig']
                for scenario,value in [('orig',orig),('agree',orig if len(options)==1 else ''),('single',orig if r['options']==1 else '')]:
                    c[scenario+'_'+outcome(value)]+=1
            cols = [s+'_'+v for s in ('orig','agree','single') for v in ('hit','known','absent','abstain')]
            fields = ['ambiguous','pair','switch','changed','always_hit','ever_hit','always_wrong','ever_wrong']+cols
            summary.append(dict(masked=int(masked),split=split,method=k,n=len(pool),**{v:c[v] for v in fields}))
            if split=='all':
                print(k,*[c[v] for v in fields[3:]])
write('summary',summary)
