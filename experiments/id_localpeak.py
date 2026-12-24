"""Peak localization with fixed #2203 verifier and within-clip controls."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.exceptions import ConvergenceWarning
from scipy.sparse.csgraph import connected_components
from scipy.signal import butter,sosfiltfilt
import warnings

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from id_joint import recordings
root = Path(sys.argv[1])
offsets = range(-44,45)


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


anchors = read(root/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
reference = read(root/'id-sharedmarks-decisions.csv','bfe28976c6532cd7b412650075b4bafe6e3ad0a9faf0a849a6e4d01624e99283')
trials = [r for r in reference if '+' not in r['omit']]
audio = recordings(root)
marks = defaultdict(list)
clock = defaultdict(list)
fingerprints = defaultdict(set)
for r in anchors:
    i,k = int(r['clip']),int(r['local'])
    assert len(marks[i])+1==int(r["mark"]) and (not marks[i] or k>marks[i][-1])
    marks[i].append(k)
    clock[r['component']].append((i,k+int(r['offset'])))
    for delta in offsets:
        v = audio[i][k-88+delta:k+353+delta]
        assert len(v)==441 and np.ptp(v)>0
        fingerprints[sha256(v).digest()].add(i)
ambiguous = {i for group in fingerprints.values() if len(group)>1 for i in group}
for group in clock.values():
    for i,t in group:
        if any(i!=j and abs(t-u)<441+88 for j,u in group):
            ambiguous.add(i)


warnings.simplefilter('error', ConvergenceWarning)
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


def save(name,rows):
    with (here/f'id-localpeak-{name}.csv').open('w') as f:
        out = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


sos = butter(4,(2000,min(20000,.45*44100)),btype='bandpass',fs=44100,output='sos')
qset = {int(r['clip']) for r in trials}
placements = []
actual,guarded = defaultdict(list),defaultdict(list)
for i in sorted(marks):
    amp = abs(sosfiltfilt(sos,audio[i]/32768.))
    for j,k in enumerate(marks[i],1):
        a = amp[k-44:k+45]
        p = int(np.argmax(a))
        tied = sum(a==a[p])>1
        edge = p in (0,88)
        peaks = (a>=np.r_[-1,a[:-1]]) & (a>=np.r_[a[1:],-1])
        competitor = any(peaks & (abs(np.arange(89)-p)>=11) & (a>=.95*a[p]))
        flag = tied or edge or competitor
        actual[i].append(p-44)
        guarded[i].append(0 if flag else p-44)
        placements.append(dict(clip=i,mark=j,query=int(i in qset),excluded=int(i in ambiguous),
                               shift=p-44,tied=int(tied),edge=int(edge),competitor=int(competitor),flag=int(flag)))
save('placements',placements)
print('scope marks moved ties edges competitors flagged signed and absolute quantiles min .1 .5 .9 max')
for scope in ('all','held','isolated'):
    part = [r for r in placements if scope=='all' or (r['query'] and (scope=='held' or not r['excluded']))]
    shifts = np.array([r['shift'] for r in part])
    print(scope,len(part),np.count_nonzero(shifts),*(sum(r[k] for r in part) for k in ('tied','edge','competitor','flag')),
          *np.quantile(shifts,[0,.1,.5,.9,1]),*np.quantile(abs(shifts),[0,.1,.5,.9,1]))


def features(i,shifts):
    c = clip[i]
    cache = {}
    for j,k in enumerate(marks[c]):
        for s in set([0]+actual[c]):
            cut = audio[c][k+s-88:k+s+353]
            v = cut-cut.mean()
            ac = np.correlate(v,v,'full')[440:]
            cache[j,s] = abs(ac[lags])/ac[0]
    out = []
    for view in shifts:
        a = np.mean([cache[j,s] for j,s in enumerate(view[c])],axis=0)
        out.append(np.r_[x[i,:9],np.maximum.reduceat(a,starts),lags[a.argmax()]])
    return out


rng = np.random.default_rng(2203)
zero = {i:[0]*len(marks[i]) for i in marks}
shifts = [zero,actual,guarded]+[{i:rng.permutation(actual[i]) for i in sorted(marks)} for _ in range(99)]
views = np.array([features(i,shifts) for i in range(len(x))])
np.testing.assert_allclose(views[:,0],x,rtol=0,atol=1e-12)
assert np.all(views[:,:,:9]==x[:,None,:9])

print('held clips, at least one move, at least two distinct shifts, isolated',
      len(qset),sum(any(actual[i]) for i in qset),sum(len(set(actual[i]))>1 for i in qset),len(qset-ambiguous))


def fit(train):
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
    def predict(q):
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
        return np.where((top>=.8)&(top>second),names[ranked.argmax(1)],''),top
    return predict


def score():
    folds = defaultdict(list)
    for r in trials:
        folds[r['date'],r['omit']].append(r)
    assert len(folds)==15
    for (d,omit),rows in sorted(folds.items()):
        predict = fit((day!=d)&(y!=omit))
        for r in rows:
            i = pos[int(r['clip'])]
            labels = predict(views[i])[0]
            assert labels[0]==r['block_base']
            assert day[i]==d and y[i]==r['label'] and (y[i]==omit)==bool(int(r['missing']))
            assert int(r['block'])==block[i]
            yield dict(date=d,clip=clip[i],block=block[i],label=y[i],omit=omit,
                       missing=int(r['missing']),excluded=int(clip[i] in ambiguous),
                       base=labels[0],peak=labels[1],guard=labels[2],
                       **{f'p{j}':v for j,v in enumerate(labels[3:])})


def report(scope,rows):
    def stats(key):
        changed = [r for r in rows if r[key]!=r['base']]
        miss = [r for r in rows if r['missing']]
        enrolled = [r for r in rows if not r['missing']]
        return [len(changed),len({r['clip'] for r in changed}),
                sum(r['base']==r['label'] for r in changed),sum(r[key]==r['label'] for r in changed),
                sum(bool(r[key]) for r in miss),sum(r[key]==r['label'] for r in enrolled),
                sum(bool(r[key]) and r[key]!=r['label'] for r in enrolled)]
    print(scope,len(rows),sum(r['missing'] for r in rows),len({r['clip'] for r in rows}))
    for key in ('base','peak','guard'):
        print(key,*stats(key))
    control = np.array([stats(f'p{j}') for j in range(99)])
    print('control_means',*(f'{v:.4f}' for v in control.mean(axis=0)))
    null = control[:,4]+control[:,6]
    actual = stats('peak')
    err = actual[4]+actual[6]
    print('errors actual mean min max controls_le',err,f'{null.mean():.4f}',null.min(),null.max(),sum(null<=err))


data = list(score())
save('decisions',data)
assert len(data)==583 and sum(r['missing'] for r in data)==190
print('scope rows missing clips')
print('method changed clips_changed lost_hits new_hits missing_issued known_hits known_wrong')
for scope,rows in [('held',data),('isolated',[r for r in data if not r['excluded']])]:
    report(scope,rows)
    for d in sorted({r['date'] for r in data}):
        report(scope+'_only_'+d,[r for r in rows if r['date']==d])
        report(scope+'_omit_'+d,[r for r in rows if r['date']!=d])
