"""One symmetric taper tested under matched proposal counts, T-2205."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import sys
import warnings

import numpy as np
from scipy.signal.windows import tukey
from scipy.sparse.csgraph import connected_components
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression

here = Path(__file__).resolve().parent
warnings.simplefilter('error', ConvergenceWarning)
sys.path.insert(0,str(here))
from id_joint import recordings
root = Path(sys.argv[1])


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


anchors = read(root/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
reference = read(Path(sys.argv[2]),'0f978bb67b462cbf86e17db5e5fabb5406a5a1474e55842ee589caca10493eca')
audio = recordings(root)
marks = defaultdict(list)
for r in anchors:
    marks[int(r['clip'])].append(int(r['local']))
offsets = (0,-22,22)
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
lags = np.arange(89,221)
starts = np.flatnonzero(np.diff(lags*10000//44100,prepend=-1))


def extract(i,s,window):
    pcm = audio[clip[i]]
    curves = []
    for k in marks[clip[i]]:
        anchor = k+s
        cut = pcm[anchor-88:anchor+353]
        assert np.array_equal(pcm[anchor-(88+s):anchor+(353-s)],pcm[k-88:k+353])
        v = (cut-cut.mean())*window
        c = np.correlate(v,v,'full')[440:]
        curves.append(abs(c[lags])/c[0])
    curve = np.mean(curves,axis=0)
    return np.r_[x[i,:9],np.maximum.reduceat(curve,starts),lags[curve.argmax()]]


assert all(len(set(day[block==b]))==1 for b in set(block))
# #2141 predict with an explicit feature array for the queries only.
def predict(train,q,x):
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
    second,top = np.sort(ranked,axis=1)[:,-2:].T
    return names[ranked.argmax(1)],top,top>second


def choose(v,unique,indices,quota,fold):
    available = [i for i in indices if unique[i]]
    if len(available)<quota:
        raise ValueError('Insufficient unique winners')
    ordered = sorted(available,key=lambda i:(-v[i],int(fold[i]['clip'])))
    if 0<quota<len(ordered) and v[ordered[quota-1]]==v[ordered[quota]]:
        print('boundary tie',fold[0]['date'],fold[0]['omit'],quota)
    return set(ordered[:quota])


def score():
    folds = defaultdict(list)
    for r in reference:
        folds[r['date'],r['omit']].append(r)
    assert len(folds)==15
    smooth = tukey(441,.10,sym=True)
    np.testing.assert_allclose(smooth,smooth[::-1],atol=1e-14)
    assert np.all(smooth[22:-22]==1) and smooth[0]==0
    for model,window in [('rect',np.ones(441)),('taper',smooth)]:
        views = np.array([[extract(i,s,window) for i in range(len(x))] for s in offsets])
        np.testing.assert_array_equal(views[:,:,:9],np.broadcast_to(x[:,:9],views[:,:,:9].shape))
        if model=='rect':
            np.testing.assert_allclose(views[0],x,rtol=0,atol=1e-12)
        for (d,omit),fold in sorted(folds.items()):
            q = np.array([pos[int(r['clip'])] for r in fold])
            train = (day!=d)&(y!=omit)
            assert np.all(day[q]==d) and len(set(q))==len(q)
            output = predict(train,views[:,q].reshape(-1,x.shape[1]),views[0])
            winners,values,unique = (z.reshape(len(offsets),len(q)) for z in output)
            fixed = np.where(unique & (values>=.8),winners,'')
            if model=='rect':
                for r,labels in zip(fold,fixed.T):
                    assert list(labels)==[r[f's{s}'] for s in offsets]
            for isolated in [0,1]:
                indices = [i for i,r in enumerate(fold) if not isolated or not int(r['ambiguous'])]
                quota = sum(bool(fold[i]['s0']) for i in indices)
                sets = [choose(v,u,indices,quota,fold) for v,u in zip(values,unique)]
                for i in indices:
                    r = fold[i]
                    info = dict(model=model,isolated=isolated,date=d,omit=omit,clip=int(r['clip']),
                                label=r['label'],missing=int(r['missing']),quota=quota,original=r['s0'])
                    for j,s in enumerate(offsets):
                        info[f'score{s}'] = values[j,i]
                        info[f'fixed{s}'] = fixed[j,i]
                        info[f'match{s}'] = winners[j,i] if i in sets[j] else ''
                    if model=='rect':
                        assert info['match0']==r['s0']
                    yield info


def report(scope,rows,policy):
    missing = sum(r['missing'] for r in rows)
    known = len(rows)-missing
    union = [r for r in rows if any(r[policy+str(s)]!=r[policy+'0'] for s in offsets)]
    print(scope,policy,'union',len(union),len(rows),len({r['clip'] for r in union}))
    for s in offsets:
        baseline = policy+'0' if s else 'original'
        key = policy+str(s)
        changed = [r for r in rows if r[baseline]!=r[key]]
        switched = sum(bool(r[baseline] and r[key]) for r in changed)
        lost = sum(r[baseline]==r['label'] for r in changed)
        gained = sum(r[key]==r['label'] for r in changed)
        false = sum(bool(r[key]) and r['missing'] for r in rows)
        wrong = sum(bool(r[key]) and not r['missing'] and r[key]!=r['label'] for r in rows)
        hits = sum(r[key]==r['label'] for r in rows)
        print(scope,policy,s,false+wrong+hits,len(changed),switched,lost,gained,
              false,missing,missing-false,hits,wrong,known,known-hits-wrong)


data = list(score())
with (here/'id-taper-decisions.csv').open('w') as f:
    writer = csv.DictWriter(f, fieldnames=data[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(data)
print('scope policy union changes trials clips')
print('scope policy shift issues changes switches lost gained false missing missing_withheld hits wrong known known_withheld')
for isolated in [0,1]:
    for model in ['rect','taper']:
        group = [r for r in data if r['isolated']==isolated and r['model']==model]
        assert len(group)==(501 if isolated else 583)
        print('model',model,'isolated',isolated)
        for policy in ['fixed','match']:
            report('all',group,policy)
            for d in sorted({r['date'] for r in group}):
                report('only_'+d,[r for r in group if r['date']==d],policy)
                report('drop_'+d,[r for r in group if r['date']!=d],policy)
