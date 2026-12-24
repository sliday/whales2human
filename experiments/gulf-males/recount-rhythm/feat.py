# all-pair lag histograms per five-minute slot, 0.3-1.6 s, 20 ms bins
import sys,os
import numpy as np
from multiprocessing import Pool
LO,HI,NB=0.3,1.6,65
N=2694*288
def clean(t,dead=0.010):
    d=np.diff(t,prepend=-1e9); return t[d>=dead]
def hist(t,NSL,base=0):
    """t sorted seconds, slot of first click; returns NSL x NB counts"""
    H=np.zeros(NSL*NB,np.float32); s=(t//300).astype(np.int64)-base; k=1
    idx=np.arange(len(t))
    while True:
        idx=idx[idx+k<len(t)]
        d=t[idx+k]-t[idx]; keep=d<HI; idx=idx[keep]; d=d[keep]
        if not len(idx): break
        m=d>=LO
        b=((d[m]-LO)/(HI-LO)*NB).astype(np.int64); b[b==NB]=NB-1
        H+=np.bincount(s[idx[m]]*NB+b,minlength=NSL*NB).astype(np.float32)
        k+=1
    return H.reshape(NSL,NB)
def job(a):
    site,i0,i1=a
    z=np.load(f'{site}_clean.npy',mmap_mode='r')
    lo,hi=np.searchsorted(z,[i0*300,i1*300]); hi2=np.searchsorted(z,i1*300+2)
    t=np.array(z[lo:hi2])
    if len(t)<2: return i0,None
    h=hist(t,i1-i0+1,i0)[:i1-i0]
    return i0,h
if __name__=='__main__':
    for s in ['GC','MC','DT']:
        t=np.load(f'{s}.npz')['t']; c=clean(t); np.save(f'{s}_clean.npy',c); print(s,len(t),len(c))
        n=np.bincount((c//300).astype(int),minlength=N)[:N]; print('  max clicks in a slot',n.max())
        # chunks balanced by clicks
        cs=np.cumsum(n.astype(float)*(1+n/60)); ed=np.unique(np.r_[0,np.searchsorted(cs,np.linspace(0,cs[-1],65))[1:-1],N])
        H=np.zeros((N,NB),np.float32)
        with Pool(8) as p:
            for i0,h in p.imap_unordered(job,[(s,int(a),int(b)) for a,b in zip(ed[:-1],ed[1:])]):
                if h is not None: H[i0:i0+len(h)]=h
        np.save(f'{s}_H.npy',H); np.save(f'{s}_n.npy',n)
