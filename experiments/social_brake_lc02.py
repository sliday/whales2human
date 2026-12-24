"""LC-02. Compare same-tag and companion forecast gains by held encounter."""
import os
os.environ.update(OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", OMP_NUM_THREADS="1")
from hashlib import file_digest
from bisect import bisect_right
from collections import defaultdict
import sys
import math

import numpy as np
from scipy.special import expit
from scipy.stats import t as student

SHA = '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
NEAR = [
    ('sw02_254', dict(a=11*3600+9*60+24, b=10*3600+28*60+51, c=10*3600+34*60+15)),
    ('sw14_119', dict(a=0, b=1870.17)),
    ('sw15_061', dict(b=0, c=3833.84)),
    ('sw15_078', dict(a=0, b=1224.22, c=2466.84)),
    ('sw15_078', dict(c=2466.84, d=3053.39)),
    ('sw15_090', dict(a=0, b=1449.72)),
    ('sw15_091', dict(a=0, b=2011.47)),
    ('sw18_140', dict(a=0, b=2093.46)),
    ('sw19_241', dict(a=0, b=4230)),
    ('sw21_215', dict(a=0, b=13570.05)),
]
FAR = [('sw17_182', dict(a=0,b=1283.)), ('sw17_186', dict(a=0,b=21907.))]


def read(path):
    tags = {d+k:{} for d,g in NEAR+FAR for k in g}
    with open(path,'rb') as f:
        if file_digest(f,'sha256').hexdigest()!=SHA:
            raise ValueError('wrong clall.txt')
        f.seek(0)
        next(f)
        for line in f:
            _,second,tag,depth = line.split()
            group = tags.get(tag.strip(b'"').decode())
            if group is not None:
                group.setdefault(float(second), math.nan if depth==b'NA' else float(depth))
    return tags


class Stream:
    def __init__(self,tags,d,g,k):
        tag = d+k
        v = tags[tag]
        x = np.array(sorted(v))
        z = np.array([v[t] for t in x])
        use = x >= 0
        if tag=='sw15_091a':
            use &= x>=6432
        if tag=='sw15_078c':
            use &= (x>=16376 if 'd' in g else x<=16316)
        if d=='sw02_254':
            use &= x+g[k]>=55200
        self.t,self.z = x[use],z[use]
        self.clock = self.t+g[k]
        h = np.r_[0.,np.diff(self.t)]
        self.h = h
        seq = np.arange(len(h))
        self.run = seq-np.maximum.accumulate(np.where((h>=.2)&(h<=2.5),0,seq))
        j = np.flatnonzero(self.run>=6)
        median = np.median(np.stack([h[j-a] for a in range(1,6)]),axis=0)
        self.late = np.zeros(len(h),bool)
        self.late[j] = h[j]>1.05*median
        self.ell = np.zeros(len(h))
        self.ell[j] = np.clip(np.log(h[j]/median),-.5,.5)

    def active(self,threshold):
        return (self.run>=threshold) & np.isfinite(self.z) & (self.z>=200)

    def last(self,cut,threshold):
        j = self.clock.searchsorted(cut,'right')-1
        valid = (j>=0)&self.active(threshold)[j]&(cut-self.clock[j]<=2.5)
        return j,valid

    def check(self,k):
        assert self.run[k]>=10
        assert self.late[k] == (self.h[k]>1.05*sorted(self.h[k-5:k])[2])


def pair(a,b,n,lag):
    active = b.active(n) & (b.clock+3<=b.clock[-1]) & (b.clock<=a.clock[-1])
    j = np.flatnonzero(active)
    v = b.clock[j]-lag
    old,q = a.last(v-60,n)
    now,w = a.last(v,n)
    for k in range(0,len(v),211):
        assert now[k]==bisect_right(a.clock,v[k])-1
        assert old[k]==bisect_right(a.clock,v[k]-60)-1
    valid = q&w
    j,now,old = j[valid],now[valid],old[valid]
    for k in range(0,len(j),137):
        b.check(j[k])
        for c,u in [(b.clock[j[k]]-lag,now[k]), (b.clock[j[k]]-lag-60,old[k])]:
            a.check(u)
            assert c-2.5<=a.clock[u]<=c and a.run[u]>=n
            assert bisect_right(a.clock,c)==u+1
    y = b.h[j+1]>=3
    assert np.array_equal(y,b.t.searchsorted(b.t[j]+3,'left')==j+1)
    h = np.sort(np.stack([b.h[j-a] for a in range(10)],axis=1),axis=1)
    med = (h[:,4]+h[:,5])/2
    spread = (h[:,8]-h[:,1])/med
    run,depth = np.log(b.run[j]),b.z[j]/1000
    f,g = b.ell[j],b.ell[j-1]
    out = np.column_stack([np.ones(len(j)),run,run**2,depth,depth**2,np.log(med),
                           np.log(spread+.01),b.late[j],f,f*f,g,g*g,a.late[old],a.late[now],y])
    assert np.isfinite(out).all()
    return j,out


def assemble(tags,groups,settings):
    result = {code:defaultdict(list) for code,_,_ in settings}
    if len(settings)>1:
        result['one'] = defaultdict(list)
    for d,g in groups:
        streams = {k:Stream(tags,d,g,k) for k in g}
        key = 'sw15_090+091' if d in ('sw15_090','sw15_091') else d
        for code,n,lag in settings:
            for k in g:
                b = streams[k]
                parts = [pair(streams[a],b,n,lag) for a in g if a!=k]
                j = np.concatenate([i for i,arr in parts])
                rows = np.concatenate([arr for i,arr in parts])
                result[code][key].append(rows)
                if code=='primary':
                    unique = np.bincount(j,minlength=len(b.t))[j]==1
                    result['one'][key].append(rows[unique])
    return {code:{d:np.concatenate(v) for d,v in part.items()} for code,part in result.items()}


def fit(x, y):
    x = np.ascontiguousarray(x)
    assert y.max() > y.min()
    b = np.zeros(x.shape[1])
    b[0] = math.log(y.mean()/(1-y.mean()))
    p = np.ones_like(b)
    p[0] = 0
    def cost(q):
        z = x@q
        return np.logaddexp(0, z).sum() - y@z + .5*(p*q)@q
    for _ in range(60):
        a = expit(x@b)
        grad = x.T@(a-y) + p*b
        if np.max(np.abs(grad)) < 1e-6:
            return b
        J = (x.T*(a*(1-a)))@x + np.diag(p)
        step = np.linalg.solve(J, grad)
        old = cost(b)
        for k in range(28):
            rate = 2.**(-k)
            trial = b-rate*step
            if cost(trial) <= old - .0001*rate*(grad@step) + 1e-9:
                b = trial
                break
        else:
            raise ArithmeticError('line search')
    raise ArithmeticError('gradient did not converge')


def models(rows):
    return [fit(rows[:,:k],rows[:,14]) for k in [7,12,13,14]]


def evaluate(rows,b):
    z = np.stack([rows[:,:len(w)]@w for w in b],axis=1)
    y = rows[:,14:15]
    loss = np.logaddexp(0,z*(1-2*y)).mean(axis=0)
    brier = ((expit(z)-y)**2).mean(axis=0)
    return np.r_[loss,brier,b[-1][-1]]


def counts(rows):
    case = rows[:,14]==1
    warn = rows[:,13]==1
    return len(rows),case.sum(),warn.sum(),(warn&case).sum()


def report(label,data,detail=False,trained=None):
    keys = sorted(data)
    rows = np.concatenate([data[k] for k in keys])
    print(label, 'rows cases warned joint', *counts(rows))
    if detail:
        for v in [0,1]:
            subset = rows[rows[:,7]==v]
            print('B warning',v,'rows cases warned joint',*counts(subset))
    ok = len(keys)>=6 and all(len(np.unique(data[k][:,i]))==2 for k in keys for i in [13,14])
    if any(not len(data[k]) for k in keys):
        print('unsupported', [k for k in keys if not len(data[k])])
        return
    scores = []
    for d in keys:
        b = trained
        if b is None:
            train = sorted(set(keys)-{d})
            assert d not in train and len(train)==len(keys)-1
            b = models(np.concatenate([data[k] for k in train]))
        scores.append(evaluate(data[d],b))
    a = np.stack(scores)
    gain = (a[:,[0,1,2]]-a[:,[1,3,3]])*1000
    if detail:
        print('group rows cases warned joint R-B B-N S-N (per 1000) N slope')
        for i,d in enumerate(keys):
            print(d,*counts(data[d]),'%.5f %.5f %.5f %.5f' % (*gain[i],a[i,-1]))
    print('log loss R B S N then Brier',' '.join('%.9f' % x for x in a[:,:8].mean(axis=0)))
    avg = gain.mean(axis=0)
    print('gain %.6f %.6f %.6f' % tuple(avg))
    h = len(keys)
    needed = math.ceil(2*h/3)
    own = np.sum(gain[:,0]>0)
    both = np.sum((gain[:,1:]>0).all(axis=1))
    pos = np.sum(a[:,-1]>0)
    print('groups',h,'own wins',own,'both wins',both,'positive A slopes',pos)
    omit = (gain.sum(axis=0)-gain)/(h-1)
    if detail:
        for d,j in zip(keys,omit):
            print('omit',d,'%.6f %.6f %.6f' % tuple(j))
    margin = student.ppf(.975,h-1)*gain[:,2].std(ddof=1)/math.sqrt(h)
    print('omission minima %.6f %.6f %.6f' % tuple(omit.min(axis=0)),
          'S-N t interval %.6f %.6f' % (avg[2]-margin,avg[2]+margin))
    if trained is None:
        positive = own>=needed and avg[0]>0
        passes = both>=needed and pos>=needed and (avg[1:]>0).all() and (omit[:,1:]>0).all()
        print('criterion', ('pass' if passes else 'fail') if ok and positive else 'inconclusive',
              'support',ok,'own control',bool(positive))
    return avg,pos


def main(path):
    if not __debug__:
        raise ValueError('assertions required')
    rng = np.random.default_rng(176702)
    toy = {}
    for k in range(8):
        r = rng.normal(size=(4000,6))
        b = rng.normal(size=(4000,5))
        old = rng.binomial(1,.2,4000)
        now = rng.binomial(1,.2,4000)
        y = rng.binomial(1,expit(-3+b[:,0]+1.5*now))
        toy[k] = np.column_stack([np.ones(len(y)),r,b,old,now,y])
    avg,pos = report('planted',toy)
    assert (avg>0).all() and pos==8
    tags = read(path)
    settings = [('primary',10,3),('long',21,3),('unbuffered',10,0),('older',10,15)]
    near = assemble(tags,NEAR,settings)
    far = assemble(tags,FAR,[('far',10,3)])['far']
    print('horizon and prefix checks passed')
    report('primary',near['primary'],True)
    for code in ['long','unbuffered','older','one']:
        report(code,near[code])
    report('far',far,True,models(np.concatenate(list(near['primary'].values()))))


if __name__=='__main__':
    main(sys.argv[1])
