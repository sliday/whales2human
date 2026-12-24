"""Exact counts under within-role exchange and phase controls."""
from itertools import permutations, product
from pathlib import Path
from runpy import run_path
import sys
import numpy as np

run=run_path(str(Path(__file__).with_name('run.py')))


def expected(x,y):
    n,m=[np.bincount(s,minlength=3) for s in (x,y)]
    N,M=len(x),len(y)
    return np.array([1-n@m/(N*M),np.sum(n*(n-1)*(M-m))/(N*(N-1)*M),
                     np.sum(m*n*(N-n))/(N*(N-1)*M)])


def counts(a,b,d):
    a,b,d=np.broadcast_arrays(a,b,d)
    return np.stack([(a!=b).sum(-1),((a!=b)&(a==d)).sum(-1),
                     ((a!=b)&(b==d)).sum(-1)],axis=-1)


def selftest():
    for x,y in [([0,0,1],[1,2]),([1,2,1,0],[2,2,1]),([0,0],[0])]:
        raw=np.array([counts(np.array([u[0]]),np.array([v[0]]),np.array([u[1]]))
                      for u,v in product(permutations(x),permutations(y))])
        assert np.allclose(raw.mean(0),expected(x,y))


def analyze(w,k,p,detail):
    observed=np.zeros(3,int)
    shuffle=np.zeros(3)
    shifts=np.zeros(3)
    total=own=used=move=possible=0
    pmfs=[np.ones(1),np.ones(1)]
    example=None
    for z in w:
        j=z['t'][z['order']==k]
        if not len(j):
            continue
        used+=1
        total+=len(j)
        i,h=(j-2,j-1) if k==121 else (j-1,j-2)
        X,Y=[np.flatnonzero(z['r']==role) for role in [1,2]]
        x,y=z['y'][X],z['y'][Y]
        shuffle+=expected(x,y)*len(j)
        def rolls(idx,u,v):
            return v[(np.searchsorted(u,idx)-np.arange(len(u))[:,None])%len(u)]
        a,b,d=rolls(i,X,x),rolls(h,Y,y),rolls(j,X,x)
        allcounts=counts(a[:,None,:],b[None,:,:],d[:,None,:])
        observed+=allcounts[0,0]
        shifts+=allcounts.mean((0,1))
        move+=int((allcounts!=allcounts[0,0]).any())
        own+=int(sum(a[0]==d[0]))
        if not example:
            for t in j:
                rows=z['part'][t-2:t+1]
                if len({r[3] for r in rows})==3:
                    example=z['key'],[r[5] for r in rows],[int(r[3]) for r in rows]
                    break
        rescues=allcounts[0,:,2]
        direct=(b==d[0]).sum(1)
        assert np.array_equal(rescues,((b==d[0])&(a[0]!=d[0])).sum(1))
        possible+=int(np.ptp(rescues)>0)
        for m,q in enumerate((rescues,direct)):
            pmfs[m]=np.convolve(pmfs[m],np.bincount(q)/len(q))
    print(p,k,'N own streams varying rescues-vary',total,own,used,move,possible,
          'observed',observed,'shuffle',shuffle.round(2),'rotations',shifts.round(2))
    for label,dist,n in zip(('rescue','match'),pmfs,(observed[2],own-observed[1]+observed[2])):
        assert np.isclose(dist.sum(),1)
        print(p,k,label,n,round(np.arange(len(dist))@dist,3),
              np.searchsorted(dist.cumsum(),[.025,.975]),round(dist[:n+1].sum(),5),round(dist[n:].sum(),5))
    if example and detail:
        print('third',p,k,example)


def screen(w):
    t=run['positions'](w,'t')
    y=run['strings'](w,'observed')
    order=np.concatenate([z['order'] for z in w])
    equal=np.array([z['part'][j-2][6]==z['part'][j-1][6] for z in w for j in z['t']])
    return run['contrast'](y,t,order,equal,True)


if __name__=='__main__':
    selftest()
    src=run['sources'](Path(sys.argv[1]))
    panels=run['windows'](src)[0]
    for p in ['early','late','S04']:
        w=panels[p]
        print('equal counts',p,screen(w))
        for k in [121,211]:
            analyze(w,k,p,True)
            for day in sorted({z['key'][0] for z in w}):
                analyze([z for z in w if z['key'][0]==day],k,day,False)
            if p=='early':
                analyze([z for z in w if z['key'][0]!='2015-03-02'],k,'noMarch2',True)
    run['display']('labelled',run['windows'](src,'labelled')[0]['late'],False)
