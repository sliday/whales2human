"""Transfer to unseen pairs with neither present, plus chronological known controls."""
import csv
import io
from contextlib import redirect_stdout
from itertools import combinations
from pathlib import Path
import runpy
import sys
import numpy as np
here = Path(__file__).parent.resolve()
sys.path.insert(0,str(here))
import id_pooledlag as main
from id_cepstrum import profile
from id_verifier import features

cache = here/'id-pooledlag-absent.csv'
if len(sys.argv)>1:
    with redirect_stdout(io.StringIO()):
        o = runpy.run_path(str(here/'id_outsiders.py'))
    p,g = o['pulse'],o['g']
    ids = sorted(o['labels'])
    with cache.open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['channel','clip','label',*[f'x{i}' for i in range(40)],*[f'c{i}' for i in range(30)]])
        for c in (0,1):
            ac,peaks = [],[]
            for i in ids:
                g['audio'][i] = o['resample_poly'](o['audio'][i,c].astype(float),147,320)
                g['links'][i] = o['linked'][i],o['times'][i,c]
                v,_,lag,_,_ = p['extract'](i)
                ac.append(v)
                peaks.append(lag)
            x = features(dict(p,g={'idx':ids},profile=ac,peak=peaks))
            for i,row in zip(ids,x):
                writer.writerow([c+1,i,o['labels'][i],*row,*profile(p,i,-88)])
with cache.open() as f:
    rows = list(csv.reader(f))[1:]
with (here/'id-pooledlag-later.csv').open() as f:
    lags = {(r['clip'],str(c)):float(r['ch'+str(c)]) for r in csv.DictReader(f) for c in (1,2)}
assert len(rows)==26 and all(float(r[42])==lags[r[1],r[0]] for r in rows)
assert not set(r[2] for r in rows)&set(main.y)
x = np.vstack([main.x,np.array(rows)[:,3:].astype(float)])
day,y = main.day,main.y
first = min(day)
full = abs(x[:,None,:40]-x[None,:,:40])
small = np.stack([np.log1p(full[:,:,39]),main.distance(x[:,9:39]),main.distance(x[:,40:])],axis=2)


def predict(train,t):
    fit = main.training(train)
    if fit is None:
        return None
    centers = [np.median(x[g[y[g]==k],39]) for k in pair]
    return np.stack([main.score(small,fit,g,t,pair)>=.8,main.score(full,fit,g,t,pair)>=.8,
                     abs(x[t,39,None]-centers)<=4.41])


print('pair channel n then any both single for pooled original direct')
for pair in combinations(sorted(set(y[day==first])),2):
    key = '/'.join(pair)
    both = np.isin(y,pair)
    train = ~both & (day!=first)
    g = np.flatnonzero(both&(day==first))
    for c in (1,2):
        t = np.arange(len(y)+13*(c-1),len(y)+13*c)
        accepted = predict(train,t)
        if accepted is None:
            print(key,'unsupported')
            break
        print(key,c,len(t),*[n for a in accepted for n in
                              (a.any(1).sum(),a.all(1).sum(),(a.sum(1)==1).sum())])
    selected = 0
    hits = np.zeros(3,int)
    wrong = np.zeros(3,int)
    for d in sorted(set(day[both])-{first}):
        t = np.flatnonzero((day==d)&both)
        result = predict(train&(day<d),t)
        if result is None:
            continue
        selected += len(t)
        for k,a in enumerate(result):
            single = a.sum(1)==1
            right = np.array(pair)[a.argmax(1)]==y[t]
            hits[k] += (single&right).sum()
            wrong[k] += (single&~right).sum()
    print(key,'known supported of eligible, true-only and wrong-only by model',selected,
          (both&(day!=first)).sum(),*np.stack([hits,wrong],axis=1).flatten())
