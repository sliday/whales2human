"""Pointwise median curves. Reuse #2193 extraction and #2141 fit with batched query scoring."""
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



def features(i, vectors, reduce=np.mean):
    a = reduce(vectors,axis=0)
    return np.r_[x[i,:9],np.maximum.reduceat(a,starts),lags[a.argmax()]]


for i in range(len(clip)):
    np.testing.assert_allclose(features(i,curves[i]),x[i],rtol=0,atol=1e-12)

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


# The frozen table specifies tested options and replay targets only.
stress = read(root/'id-crossedmark-decisions.csv','c1015c80cccb494a31dc528bc74d57563a262e08202006b6d4041467a6d55116')
folds = defaultdict(list)
for r in reference:
    if '+' not in r['omit']:
        folds[r['date'],r['omit'],'original'].append(r)
for r in stress:
    if r['model']=='block_one':
        folds[r['date'],r['omit'],'swap'].append(r)



def matched(group):
    from math import fsum
    names = ('mean','median')
    cap = min(fsum(r['weight'] for r in group if r[m]) for m in names)
    for m in names:
        levels = defaultdict(list)
        for r in group:
            r[m+'_keep'] = 0.
            if r[m]:
                levels[r[m+'_score']].append(r)
        budget = cap
        for score in sorted(levels,reverse=True):
            tied = levels[score]
            mass = fsum(r['weight'] for r in tied)
            keep = min(1.,max(0.,budget/mass))
            if abs(keep-round(keep))<1e-10:
                keep = float(round(keep))
            for r in tied:
                r[m+'_keep'] = keep
            budget -= mass*keep
        assert abs(budget)<1e-9


def compare(d,omit,panel,rows,predict,original):
    counts = Counter(r['clip'] for r in rows)
    group = []
    for start in range(0,len(rows),32):
        chunk = rows[start:start+32]
        vectors = []

        for r in chunk:
            i = pos[int(r['clip'])]
            marks = curves[i].copy()
            if panel=='swap':
                marks[int(r['mark'])-1] = curves[pos[int(r['donor'])]][int(r['donor_mark'])-1]

            vectors.extend([features(i,marks),features(i,marks,np.median)])
        pred,score = predict(np.array(vectors))
        for r,(a,b),(p,q) in zip(chunk,pred.reshape(-1,2),score.reshape(-1,2)):
            i = pos[int(r['clip'])]
            assert day[i]==d and y[i]==r['label']
            assert a==r.get('block_base',r.get('swap'))
            if panel=='original':
                original[i] = (a,b)
            else:
                assert original[i][0]==r['base']
            group.append(dict(panel=panel,date=d,omit=omit,clip=clip[i],
                              mark=r.get('mark',''),donor=r.get('donor',''),donor_mark=r.get('donor_mark',''),
                              label=y[i],other=r.get('other',''),intact_mean=original[i][0],intact_median=original[i][1],
                              mean=a,median=b,mean_score=float(p),median_score=float(q),weight=1/counts[r['clip']]))
    matched(group)
    return group


data = []
for d,omit in sorted({k[:2] for k in folds}):
    predict = fit((day!=d)&(y!=omit))
    original = {}
    for panel in ('original','swap'):
        data.extend(compare(d,omit,panel,folds.get((d,omit,panel),[]),predict,original))
with (here/'id-robustcurve-decisions.csv').open('w') as f:
    out = csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n')
    out.writeheader()
    out.writerows(data)


def report(key,group):
    from math import fsum
    def total(condition):
        return fsum(r['weight'] for r in group if condition(r))

    print(key,'rows missing known',len(group),sum(r['label']==r['omit'] for r in group),
          sum(r['label']!=r['omit'] for r in group),'units',
          *(f'{total(lambda r:(r["label"]==r["omit"])==missing):.3f}' for missing in (True,False)))
    for matched_volume in (False,True):
        def weight(r,m):
            return r[m+'_keep'] if matched_volume else float(bool(r[m]))
        differing = {(r['date'],r['omit']) for r in group if
                     (weight(r,'mean')!=weight(r,'median') or
                     (weight(r,'mean') and r['mean']!=r['median']))}
        print('matched' if matched_volume else 'fixed',len(differing),'of',
              len({(r['date'],r['omit']) for r in group}),'folds differ')
        for m in ('mean','median'):
            def count(condition):
                return fsum(r['weight']*weight(r,m) for r in group if condition(r))
            false = count(lambda r:r['label']==r['omit'])
            hits = count(lambda r:r['label']==r[m])
            wrong = count(lambda r:r['label']!=r['omit'] and r['label']!=r[m])
            donor = count(lambda r:r['other']==r[m] and r['other'] not in (r['label'],r['intact_'+m]))
            print(m,*(f'{v:.5f}' for v in (false,hits,wrong,donor,false+hits+wrong)))
    for a,b in [('mean','median')]+([('intact_mean','mean'),('intact_median','median')] if group[0]['panel']=='swap' else []):
        lost = total(lambda r:r[a]==r['label'] and not r[b])
        changed = total(lambda r:r[a]==r['label'] and r[b] and r[b]!=r['label'])
        new = [total(lambda r:(r['label']==r['omit'])==missing and r[b] and r[b] not in (r['label'],r[a]))
               for missing in (True,False)]
        print(a,b,*(f'{v:.5f}' for v in (lost,changed,*new)))


for panel in ('original','swap'):
    group = [r for r in data if r['panel']==panel]
    assert len(group)==(583 if panel=='original' else 11916)
    print(panel,'false hits wrong new_donor issued')
    print('fixed transitions: correct_to_refusal correct_to_wrong new_wrong_missing new_wrong_enrolled')
    report('all',group)
    for d in sorted({r['date'] for r in group}):
        report(d,[r for r in group if r['date']==d])
        if panel=='swap':
            report('omit '+d,[r for r in group if r['date']!=d])
