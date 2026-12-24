"""Fixed training, shifted query cuts. Replay in id-markoffset.md."""
from collections import Counter, defaultdict
import csv
from pathlib import Path
import runpy
import warnings

import numpy as np
from scipy.sparse.csgraph import connected_components
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression

here = Path(__file__).resolve().parent
warnings.simplefilter('error', ConvergenceWarning)
src = runpy.run_path(str(here/'id_markoffset_support.py'))
root,read,audio,marks,offsets = (src[k] for k in ('root','read','audio','marks','offsets'))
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


def extract(i,s):
    pcm = audio[clip[i]]
    curves = []
    for k in marks[clip[i]]:
        anchor = k+s
        cut = pcm[anchor-88:anchor+353]
        assert np.array_equal(pcm[anchor-(88+s):anchor+(353-s)],pcm[k-88:k+353])
        v = cut-cut.mean()
        c = np.correlate(v,v,'full')[440:]
        curves.append(abs(c[lags])/c[0])
    curve = np.mean(curves,axis=0)
    return np.r_[x[i,:9],np.maximum.reduceat(curve,starts),lags[curve.argmax()]]


views = np.array([[extract(i,s) for i in range(len(x))] for s in offsets])
np.testing.assert_allclose(views[0],x,rtol=0,atol=1e-12)
assert np.all(views[:,:,:9]==x[:,:9])
assert all(len(set(day[block==b]))==1 for b in set(block))
# #2141 predict with an explicit feature array for the queries only.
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
    second,top = np.sort(ranked,axis=1)[:,-2:].T
    return np.where((top>=.8)&(top>second),names[ranked.argmax(1)],'')


def score():
    folds = defaultdict(list)
    for r in src['trials']:
        folds[r['date'],r['omit']].append(r)
    assert len(folds)==15
    for (d,omit),rows in sorted(folds.items()):
        q = np.array([pos[int(r['clip'])] for r in rows])
        train = (day!=d)&(y!=omit)
        assert np.all(day[q]==d) and len(set(q))==len(q)
        inputs = views[:,q].reshape(-1,x.shape[1])
        output = predict(train,inputs).reshape(len(offsets),len(q))
        for r,i,labels in zip(rows,q,output.T):
            assert labels[0]==r['block_base']
            assert y[i]==r['label'] and (y[i]==omit)==bool(int(r['missing']))
            assert int(r['block'])==block[i]
            yield dict(date=d,clip=clip[i],block=block[i],label=y[i],omit=omit,
                       missing=int(r['missing']),ambiguous=int(clip[i] in src['ambiguous']),
                       **{f's{s}':v for s,v in zip(offsets,labels)})


def report(scope,rows):
    n = len(rows)
    missing = sum(r['missing'] for r in rows)
    known = n-missing
    original = sum(r['s0']==r['label'] for r in rows)
    union = [r for r in rows if any(r['s0']!=r[f's{s}'] for s in [-22,22])]
    print(scope,'either_primary',len(union),n,len({r['clip'] for r in union}),
          len({r['clip'] for r in rows}))
    for s in offsets:
        key = f's{s}'
        changed = [r for r in rows if r['s0']!=r[key]]
        switched = sum(bool(r['s0'] and r[key]) for r in changed)
        lost = sum(r['s0']==r['label'] for r in changed)
        gained = sum(r[key]==r['label'] for r in changed)
        false = sum(bool(r[key]) and r['missing'] for r in rows)
        wrong = sum(bool(r[key]) and not r['missing'] and r[key]!=r['label'] for r in rows)
        hits = original-lost+gained
        if s==0:
            f0,w0 = false,wrong
        ratios = [(len(changed),n),(lost,original),(false-f0,missing),(wrong-w0,known)]
        passes = all(a<=b*limit for (a,b),limit in zip(ratios,[.05,.05,.02,.02]) if b)
        print(scope,s,len(changed),n,len({r['clip'] for r in changed}),switched,lost,gained,
              false,missing,missing-false,hits,wrong,known,known-hits-wrong,
              *(f'{100*a/b:.3f}' if b else '-' for a,b in ratios),int(passes))


data = list(score())
assert len(data)==583 and sum(r['missing'] for r in data)==190
with (here/'id-markoffset-decisions.csv').open('w') as f:
    writer = csv.DictWriter(f, fieldnames=data[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(data)
print('scope either_primary changed trials changed_clips clips')
print('scope shift changed trials changed_clips switched lost gained false missing missing_withheld',
      'hits wrong known known_withheld pct_changed pct_lost delta_false_pp delta_wrong_pp stable')
for key,rows in [('all',data),('isolated',[r for r in data if not r['ambiguous']])]:
    report(key,rows)
    for d in sorted({r['date'] for r in rows}):
        report(key+'_only_'+d,[r for r in rows if r['date']==d])
        report(key+'_drop_'+d,[r for r in rows if r['date']!=d])
