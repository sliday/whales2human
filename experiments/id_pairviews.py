"""Recompute both branches with NumPy, then audit consensus corrections."""
import csv
from pathlib import Path
import numpy as np

here = Path(__file__).resolve().parent
def read(name):
    with (here/f'id-{name}.csv').open() as f:
        return list(csv.DictReader(f))

names = np.array(['5560','5561'])
days = ['2005-02-03','2005-02-17']
data = [r for r in read('pooledlag-features') if r['label'] in names
        and r['day'] in ['2005-01-23',*days]]
y, day, clip = (np.array([r[k] for r in data]) for k in ('label','day','clip'))
ref = day=='2005-01-23'
test = ~ref
assert ref.sum()==41 and test.sum()==61
frames = {r['clip']:int(r['frames']) for r in read('pairtiming-frames')}
def mat(prefix,start,end):
    return np.array([[float(r[prefix+str(j)]) for j in range(start,end)] for r in data])

def vote(scores):
    assert np.isfinite(scores).all()
    return np.where(scores[:,0]==scores[:,1],'',names[scores.argmax(1)])

gaps = mat('x',0,9)
tempo = np.log((np.array([frames[i] for i in clip])/44100-1)/(gaps>0).sum(1))
z = np.column_stack([gaps,tempo])
sd = z[ref].std(0)
z = z[:,sd>0]/sd[sd>0]
centers = np.array([z[ref & (y==n)].mean(0) for n in names])
timing = vote(-((z[test,None,:]-centers)**2).sum(2))

def cosine(x):
    x -= x.mean(1,keepdims=True)
    norm = np.linalg.norm(x,axis=1,keepdims=True)
    x /= np.where(norm>0,norm,1)
    return x[test]@x[ref].T

ac,ce = cosine(mat('x',9,39)),cosine(mat('c',0,30))
def pool(sim):
    return vote(np.column_stack([np.median(sim[:,y[ref]==n],axis=1) for n in names]))

pulse = pool(np.minimum(ac,ce))
lag = mat('x',39,40).ravel()
base = pool(ac+ce-np.log1p(abs(lag[test,None]-lag[ref])))
costs = {r['clip']:r for r in read('tailgate-costs') if r['panel']=='all' and r['method']=='profile'}
assert np.array_equal(base,vote(-np.array([[float(costs[i][k]) for k in names] for i in clip[test]])))
for key,pred in [('timing',timing),('acoustic',pulse)]:
    votes = {r['clip']:r['vote'] for r in read(f'pair{key}-votes')}
    assert votes==dict(zip(clip[test],pred))

agree = (timing==pulse)&(timing!='')
joint = np.where(agree,timing,base)
truth = y[test]
def accuracy(pred,mask):
    return np.mean([np.mean((pred[g]==truth[g])+.5*(pred[g]=='')) for n in names
                    for g in [mask & (truth==n)]])

print('day n base timing pulse joint agree correct fixes breaks')
scores = []
for d in days:
    m = day[test]==d
    scores.append([accuracy(p,m) for p in (base,timing,pulse,joint)])
    print(d,m.sum(),*np.round(scores[-1],6),(agree&m).sum(),
          (agree&m&(joint==truth)).sum(),(m&(joint==truth)&(base!=truth)).sum(),
          (m&(joint!=truth)&(base==truth)).sum())
print('equal dates',*np.round(np.mean(scores,axis=0),6))
print('hits',*[(p==truth).sum() for p in (base,timing,pulse,joint)])
for i in np.flatnonzero(base!=joint):
    print('changed',clip[test][i],truth[i],base[i],joint[i])
