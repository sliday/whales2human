"""Verify every issued decision with damped Newton and an explicit Hessian."""
from pathlib import Path
import csv
import sys
import numpy as np
from scipy.special import logsumexp
sys.path.insert(0,str(Path(__file__).parent.resolve()))
import id_blindpadding as src


def newton(x,y,w,test):
    mu = (w@x)/sum(w)
    sd = np.sqrt((w@(x-mu)**2)/sum(w))
    sd[np.ptp(x,axis=0)==0] = 1
    z = np.c_[(x-mu)/sd,np.ones(len(x))]
    k = y.max()+1
    q = np.zeros((k,z.shape[1]))
    reg = np.ones_like(q)
    reg[:,-1] = 0
    target = np.eye(k)[y]
    def loss(a):
        u = z@a.T
        return w@(logsumexp(u,axis=1)-u[np.arange(len(y)),y])+.5*np.sum(reg*a*a)
    for _ in range(80):
        u = z@q.T
        p = np.exp(u-logsumexp(u,axis=1)[:,None])
        g = ((p-target)*w[:,None]).T@z+reg*q
        if abs(g).max()<1e-7:
            break
        v = (p[:,:,None]*np.eye(k)-p[:,:,None]*p[:,None,:])*w[:,None,None]
        h = np.einsum('iab,ij,il->ajbl',v,z,z,optimize=True).reshape(q.size,q.size)
        h += np.diag(reg.ravel()+1e-8)
        delta = np.linalg.solve(h,g.ravel()).reshape(q.shape)
        for t in range(30):
            new = q-delta*2.**(-t)
            if loss(new)<=loss(q)+1e-11:
                q = new
                break
    assert abs(g).max()<1e-6
    u = np.c_[(test-mu)/sd,np.ones(len(test))]@q.T
    return np.exp(u-logsumexp(u,axis=1)[:,None])


src.fit = newton
with (src.here/'id-blindpadding-decisions.csv').open() as f:
    count = 0
    for a,b in zip(csv.DictReader(f),src.score(),strict=True):
        assert all(a[k]==str(b[k]) for k in a if k!='top')
        assert abs(float(a['top'])-b['top'])<1e-5
        count += 1
print(count,'decisions verified')
