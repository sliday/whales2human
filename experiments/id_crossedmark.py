"""One query pulse from a different row. Run from a checkout with ../inputs."""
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
sys.path.insert(0,str(here))
from id_joint import recordings
warnings.simplefilter('error', ConvergenceWarning)
root = Path(sys.argv[1])


def read(path, digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


anchors = read(root/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
reference = read(root/'id-sharedmarks-decisions.csv','bfe28976c6532cd7b412650075b4bafe6e3ad0a9faf0a849a6e4d01624e99283')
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
audio = recordings(root)
lags = np.arange(89,221)
starts = np.flatnonzero(np.diff(lags*10000//44100,prepend=-1))
curves = defaultdict(list)
clocks = defaultdict(list)
freq = Counter(r['window'] for r in anchors)
for r in anchors:
    i = pos[int(r['clip'])]
    k = int(r['local'])
    j = len(curves[i])
    assert int(r['mark'])==j+1
    v = audio[clip[i]][k-88:k+353]
    assert len(v)==441
    v = v-v.mean()
    c = np.correlate(v,v,'full')[440:]
    curves[i].append(abs(c[lags])/c[0] if c[0] else np.zeros(len(lags)))
    clocks[r['component']].append((i,j,k+int(r['offset']),bool(c[0]) and freq[r['window']]==1))


def features(i, vectors):
    a = np.mean(vectors,axis=0)
    return np.r_[x[i,:9],np.maximum.reduceat(a,starts),lags[a.argmax()]]


for i in range(len(clip)):
    np.testing.assert_allclose(features(i,curves[i]),x[i],rtol=0,atol=1e-12)

options = defaultdict(list)
for marks in clocks.values():
    valid = [(i,j) for i,j,t,u in marks if u and sum(abs(t-m[2])<441 for m in marks)==1]
    for i,j in valid:
        for h,k in valid:
            if i==h:
                continue
            assert day[i]==day[h]
            v = curves[i]
            delete = features(i,v[:j]+v[j+1:])
            swap = features(i,v[:j]+[curves[h][k]]+v[j+1:])
            options[i].append((j,h,k,delete,swap))

print('day clips eligible pairs distinct_label_pairs')
for d in sorted(set(day)):
    q = np.flatnonzero(day==d)
    print(d,len(q),sum(bool(options[i]) for i in q),sum(len(options[i]) for i in q),
          sum(y[i]!=y[h] for i in q for j,h,k,*_ in options[i]))
assert sum(map(len,options.values()))==3900

# #2141 predict with an explicit feature array for the queries only.
def predict(train,q,weighted):
    z,t,a,b = x[train],day[train],y[train],block[train]
    i,j = np.triu_indices(len(z),1)
    keep = t[i]!=t[j]
    i,j = i[keep],j[keep]
    same = a[i]==a[j]
    # One unit per cross-date component pair within its label cell.
    # A component has exactly one date, so every endpoint product is complete.
    endpoints = list(zip(a,b))
    count = Counter(endpoints)
    size = np.array([count[k] if weighted else 1 for k in endpoints])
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
    second,top = np.sort(ranked,axis=1)[:,-2:].T
    return np.where((top>=.8)&(top>second),names[ranked.argmax(1)],'')


ref = {(r['date'],r['omit'],int(r['clip'])):r for r in reference}


def layouts():
    for d in sorted(set(day)):
        eligible = {a for a in set(y) if len(set(day[y==a])-{d})>=2}
        q = np.flatnonzero((day==d)&np.isin(y,sorted(eligible)))
        if len(set(y[q]))>=2:
            for omit in sorted(set(y[q]))+['5560+5561']:
                train = (day!=d)&~np.isin(y,omit.split('+'))
                for fit in ('block','clip'):
                    yield fit+('_pair' if '+' in omit else '_one'),d,q,omit,train
        if len(set(day[day<d]))>=2:
            yield 'forward',d,np.flatnonzero(day==d),'none',day<d


def decisions():
    checked = 0
    forward = Counter()
    for model,d,q,omit,train in layouts():
        trials = [(i,*t) for i in q for t in options[i]]
        z = np.array([x[i] for i in q]+[v for *_,a,b in trials for v in (a,b)])
        preds = predict(train,z,model.startswith('block'))
        base = dict(zip(q,preds[:len(q)]))
        names = set(y[train])
        for i in q:
            if model!='forward':
                assert base[i]==ref[d,omit,clip[i]][model.split('_')[0]+'_base']
                checked += 1
            else:
                forward['missing' if y[i] not in names else 'known'] += 1
                if base[i]:
                    forward['false' if y[i] not in names else 'hit' if base[i]==y[i] else 'wrong'] += 1
        for (i,j,h,k,*_), (a,b) in zip(trials,preds[len(q):].reshape(-1,2)):
            yield dict(model=model,date=d,omit=omit,clip=clip[i],mark=j+1,donor=clip[h],donor_mark=k+1,
                       label=y[i],other=y[h],known=int(y[i] in names),available=int(y[h] in names),
                       base=base[i],delete=a,swap=b)
    assert checked==2*len(reference)
    assert forward==dict(missing=12,known=132,false=8,hit=32,wrong=2)
    print('baseline checks',checked,dict(forward))


data = list(decisions())
with (here/'id-crossedmark-decisions.csv').open('w') as f:
    out = csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n')
    out.writeheader()
    out.writerows(data)


def state(r,k):
    return 'R' if not r[k] else ('C' if r[k]==r['label'] else 'W')


def summarize(rows,donor=False):
    # Equal weight per option within mask, then mask, clip and date.
    cells = defaultdict(list)
    for r in rows:
        if donor:
            v = [int(r[k]==r['other']) for k in ('delete','swap')]
        else:
            v = [int(state(r,k)==s) for k in ('base','delete','swap') for s in 'CWR']
        cells[r['date'],r['clip'],r['omit']].append(v)
    n = [len(rows)]
    raw = np.sum([np.sum(v,axis=0) for v in cells.values()],axis=0)
    for _ in range(3):
        n.append(len(cells))
        nxt = defaultdict(list)
        for key,v in cells.items():
            nxt[key[:-1]].append(np.mean(v,axis=0))
        cells = nxt
    mean = np.mean(cells[()],axis=0)*100
    print(*n,'raw',*map(int,raw),'pct',*(f'{a:.4f}' for a in mean),end='')
    if donor:
        print(' delta',f'{mean[1]-mean[0]:+.4f}')
    else:
        print()


for model in dict.fromkeys(r['model'] for r in data):
    panel = [r for r in data if r['model']==model]
    diff = [r for r in panel if r['other']!=r['label']]
    target = [r for r in diff if r['available'] and r['base']!=r['other']]
    print('\n',model,'new donor: pairs clip_masks clips days raw del swap pct del swap delta')
    if target:
        summarize(target,True)
        for known in (1,0):
            t = [r for r in target if r['known']==known]
            if t:
                print('known' if known else 'absent',end=' ')
                summarize(t,True)
        for k in ('delete','swap'):
            issued = [r for r in target if r[k]==r['other']]
            print(k,'affected clips',len(set(r['clip'] for r in issued)))
        for d in sorted({r['date'] for r in target}):
            for flag in (True,False):
                t = [r for r in target if (r['date']==d)==flag]
                if t:
                    print('only' if flag else 'omit',d,end=' ')
                    summarize(t,True)
    else:
        print('unsupported')
    print('subset query initial pairs clip_masks clips days raw then pct, C W R for base delete swap')
    for key,p in [('all',panel),('different',diff)]:
        for known in (1,0):
            for initial in ('any','C','W','R'):
                sub = [r for r in p if r['known']==known and (initial=='any' or state(r,'base')==initial)]
                if sub:
                    print(key,'known' if known else 'absent',initial,end=' ')
                    summarize(sub)
