"""Nested risk prediction for T-2203. See id-edgeenergy.md."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import sys
from sklearn.metrics import average_precision_score
from pathlib import Path
import runpy
import warnings

import numpy as np
from scipy.sparse.csgraph import connected_components
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression

here = Path(__file__).resolve().parent
warnings.simplefilter('error', ConvergenceWarning)
parent = Path(sys.argv[2]) if len(sys.argv)>2 else here
helper = parent/'id_markoffset_support.py'
if sha256(helper.read_bytes()).hexdigest()!='2370bb310558c1115b34854f8ce4dd3dee44125fc09a020c66aca3928f8838bf':
    raise ValueError(helper)
src = runpy.run_path(str(helper))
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
    return np.where((top>=.8)&(top>second),names[ranked.argmax(1)],''),top,top-second


def edge(i):
    ratios = []
    for k in marks[clip[i]]:
        v = audio[clip[i]][k-88:k+353]
        e = (v-v.mean())**2
        ratios.append([e[:22].sum()/e.sum(),e[-22:].sum()/e.sum()])
    return np.log(1e-12+np.mean(ratios,axis=0))


edges_x = np.array([edge(i) for i in range(len(x))])
reference = read(parent/'id-markoffset-decisions.csv',
                 '0f978bb67b462cbf86e17db5e5fabb5406a5a1474e55842ee589caca10493eca')
folds = defaultdict(list)
for r in reference:
    folds[r['date'],r['omit']].append(r)
dates = sorted({r['date'] for r in reference})


def examples(held):
    for (d,omit),rows in sorted(folds.items()):
        q = np.array([pos[int(r['clip'])] for r in rows])
        train = (day!=d)&(day!=held)&(y!=omit)
        assert np.all(day[q]==d) and set(y[train])==set(y)-{omit}
        assert held not in day[train] and d not in day[train]
        z = views[:3,q].reshape(-1,x.shape[1])
        labels,top,gap = predict(train,z)
        out = labels.reshape(3,len(q)).T
        for r,i,o,v,g in zip(rows,q,out,top[:len(q)],gap[:len(q)]):
            if d==held:
                assert list(o)==[r['s0'],r['s-22'],r['s22']]
            yield dict(date=d,clip=int(clip[i]),omit=omit,ambiguous=int(r['ambiguous']),
                       distance=abs(v-.80),gap=g,issue=int(bool(o[0])),
                       left=edges_x[i,0],right=edges_x[i,1],
                       earlier=int(o[0]!=o[1]),later=int(o[0]!=o[2]))


def weights(rows):
    counts = Counter(r['clip'] for r in rows)
    return np.array([1/counts[r['clip']] for r in rows])


def predict_risk(train,test,direction):
    base = ['distance','gap','issue']
    keys = ['right','left'] if direction=='earlier' else ['left','right']
    target = np.array([r[direction] for r in train])
    assert len(set(target))==2
    for name,extra in zip(['base','depart','opposite'],[[],keys[:1],keys[1:]]):
        def design(rows):
            return np.array([[r[k] for k in base+extra] for r in rows])
        a,b = design(train),design(test)
        mean,sd = a.mean(0),a.std(0)
        sd[sd==0] = 1
        model = LogisticRegression(C=1,max_iter=2000,tol=1e-9)
        model.fit((a-mean)/sd,target,sample_weight=weights(train))
        p = model.predict_proba((b-mean)/sd)[:,1]
        for r,v in zip(test,p):
            r[name] = v


def evaluate(rows):
    w = weights(rows)
    t = np.array([r['changed'] for r in rows])
    metrics = []
    for key in ('base','depart','opposite'):
        p = np.array([r[key] for r in rows])
        metrics.append(np.average((p-t)**2,weights=w))
        metrics.append(average_precision_score(t,p,sample_weight=w) if t.sum() else np.nan)
    return np.array(metrics)


def report(scope,rows):
    values = evaluate(rows)
    print(scope,len(rows),len({r['clip'] for r in rows}),sum(r['changed'] for r in rows),
          *(f'{v:.7f}' for v in values))
    return values


def run():
    data = []
    print('held isolated train_trials train_clips earlier_changes later_changes')
    for held in dates:
        cases = list(examples(held))
        assert len(cases)==583
        for isolated in [0,1]:
            subset = [r for r in cases if not isolated or not r['ambiguous']]
            train = [r for r in subset if r['date']!=held]
            test = [r for r in subset if r['date']==held]
            assert not set(r['clip'] for r in train).intersection(r['clip'] for r in test)
            print(held,isolated,len(train),len({r['clip'] for r in train}),
                  sum(r['earlier'] for r in train),sum(r['later'] for r in train))
            for direction in ('earlier','later'):
                out = [dict(r,isolated=isolated,direction=direction,changed=r[direction]) for r in test]
                predict_risk(train,out,direction)
                data.extend(out)
    with (here/'id-edgeenergy-decisions.csv').open('w') as f:
        writer = csv.DictWriter(f, fieldnames=data[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(data)
    for isolated in [0,1]:
        for direction in ['earlier','later']:
            group = [r for r in data if r['isolated']==isolated and r['direction']==direction]
            print('isolated',isolated,direction,'trials clips changes Brier AP (base departing opposite)')
            report('pooled',group)
            values = []
            for d in dates:
                values.append(report(d,[r for r in group if r['date']==d]))
                report('drop_'+d,[r for r in group if r['date']!=d])
            print('date_mean_Brier',*(f'{v:.7f}' for v in np.mean(values,axis=0)[::2]))


if __name__=='__main__':
    run()
