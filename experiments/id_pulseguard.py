"""Stability veto. Reuse #2193 extraction and #2141 fit with batched query scoring."""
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



def features(i, vectors):
    a = np.mean(vectors,axis=0)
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
    # No status, donor or label.
    from math import fsum
    budget = fsum(r['weight'] for r in group if r['guard'])
    levels = defaultdict(list)
    for r in group:
        r['score_keep'] = 0.
        if r['answer']:
            levels[r['score']].append(r)
    for score in sorted(levels,reverse=True):
        tied = levels[score]
        mass = fsum(r['weight'] for r in tied)
        keep = min(1.,max(0.,budget/mass))
        if abs(keep-round(keep))<1e-10:
            keep = float(round(keep))
        for r in tied:
            r['score_keep'] = keep
        budget -= mass*keep
    assert abs(budget)<1e-9


def veto(d,omit,panel,rows,predict):
    counts = Counter(r['clip'] for r in rows)
    group = []
    for start in range(0,len(rows),32):
        chunk = rows[start:start+32]
        vectors = []
        bounds = []
        for r in chunk:
            i = pos[int(r['clip'])]
            marks = curves[i].copy()
            if panel=='swap':
                marks[int(r['mark'])-1] = curves[pos[int(r['donor'])]][int(r['donor_mark'])-1]
            vectors.append(features(i,marks))
            if len(marks)>1:
                for j in range(len(marks)):
                    vectors.append(features(i,marks[:j]+marks[j+1:]))
            bounds.append(len(vectors))
        pred,score = predict(np.array(vectors))
        a = 0
        for r,b in zip(chunk,bounds):
            i = pos[int(r['clip'])]
            assert day[i]==d and y[i]==r['label']
            assert pred[a]==r.get('block_base',r.get('swap'))
            answer = pred[a]
            stable = bool(answer) and b>a+1 and all(p==answer for p in pred[a+1:b])
            group.append(dict(panel=panel,date=d,omit=omit,clip=clip[i],block=block[i],
                              mark=r.get('mark',''),donor=r.get('donor',''),donor_mark=r.get('donor_mark',''),
                              label=y[i],other=r.get('other',''),original=r.get('base',answer),
                              answer=answer,score=float(score[a]),deletions='|'.join(pred[a+1:b]),
                              guard=int(stable),weight=1/counts[r['clip']]))
            a = b
    matched(group)
    return group


data = []
for d,omit in sorted({k[:2] for k in folds}):
    predict = fit((day!=d)&(y!=omit))
    for panel in ('original','swap'):
        data.extend(veto(d,omit,panel,folds.get((d,omit,panel),[]),predict))
with (here/'id-pulseguard-decisions.csv').open('w') as f:
    out = csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n')
    out.writeheader()
    out.writerows(data)


def report(key,group,components=False):
    from math import fsum
    cnt = Counter((r['block'],r['label']==r['omit']) for r in group)
    folds_here = {(r['date'],r['omit']) for r in group}
    diff = {(r['date'],r['omit']) for r in group if r['guard']!=r['score_keep']}
    print(key,'rows folds differing',len(group),len(folds_here),len(diff))
    for method in ('base','guard','score_keep'):
        weights = [1/cnt[r['block'],r['label']==r['omit']] if components else r['weight'] for r in group]
        missing = fsum(w for r,w in zip(group,weights) if r['label']==r['omit'])
        known = fsum(weights)-missing
        F,H,W,D = ([],[],[],[])
        for r,w in zip(group,weights):
            if not r['answer']:
                continue
            v = w*r.get(method,1)
            if r['label']==r['omit']:
                F.append(v)
            elif r['label']==r['answer']:
                H.append(v)
            else:
                W.append(v)
            if r['answer']==r['other'] and r['other'] not in (r['label'],r['original']):
                D.append(v)
        false,hits,wrong,donor = map(fsum,(F,H,W,D))
        print(method,*(f'{v:.5f}' for v in (missing,known,false,hits,wrong,donor,
               100*false/missing if missing else np.nan,100*hits/known if known else np.nan,
               100*hits/(hits+wrong) if hits+wrong else np.nan)))


for panel in ('original','swap'):
    group = [r for r in data if r['panel']==panel]
    if panel=='original':
        assert len(group)==583 and sum(r['label']==r['omit'] for r in group)==190
    print(panel,'missing known false hits wrong new_donor false_pct coverage_pct precision_pct')
    report('all',group)
    if panel=='original':
        report('components',group,True)
    else:
        print('raw missing known new_donor',sum(r['label']==r['omit'] for r in group),
              sum(r['label']!=r['omit'] for r in group),
              sum(r['answer']==r['other'] and r['other'] not in (r['label'],r['original']) for r in group))
    for d in sorted({r['date'] for r in group}):
        report(d,[r for r in group if r['date']==d])
        if panel=='original':
            report('omit '+d,[r for r in group if r['date']!=d])
