import sys,os; sys.path.insert(0,'.')
import numpy as np
from bcd import *
rng=np.random.default_rng(51); cut=2392*288
hs={}
for s in S:
    x=np.load(f'{s}.npz')['x']; xs=(x[:,0]//300).astype(int); k=xs<N; f=np.nan_to_num(x[k,3:]); sm=np.zeros(N,bool); sm[xs[k]]=f[:,0]>0; hs[s]=sm
for v in [('aug_loso',.7,20),('sqrt_loso',0,20),('aug_loso',.8,20)]:
    lab={s:labels(s,*v) for s in S}; R=rowsC(*v,relabel=lab)
    lu={}
    for s in S:
        q=lab[s][0].copy(); q[hs[s]&~((q>0)&(q<3))]=0; lu[s]=(q,lab[s][1])
    Ru=rowsC(*v,relabel=lu); print(v,'union labels C',[countC(Ru,g,rng) for g in (0,6,12)])
    k=(Ru[:,0]==0)&(Ru[:,4]>=cut); print('   GC10',[countC(Ru[k],g,rng) for g in (0,6,12)],'rest',[countC(Ru[~k],g,rng) for g in (0,6,12)])
    V=visits(*v,relabel=lab,edge=False)
    for m in (3,6):
        lb={s:(lab[s][0].copy(),lab[s][1]) for s in S}
        for si,wk,f,l,ns,nl,a,b in V:
            q=lb[S[si]][0]; i=np.arange(a,b+1); kk=i[(q[a:b+1]>=0)&(q[a:b+1]<3)]
            for w in (kk[:m],kk[-m:]): w=w[q[w]>0]; q[w]=3
        r=rowsC(*v,relabel=lb); print('   edges of ALL group visits cleaned',m,[countC(r,g,rng) for g in (0,6,12)])
    for lo,hi in ((1,1),(2,2),(3,5),(6,12),(13,9999)):
        r=R[(R[:,6]>=lo)&(R[:,6]<=hi)]; print(f'   slow slots in episode {lo}-{hi}: C0',countC(r,0,rng),'C30',countC(r,6,rng)[:2],'C60',countC(r,12,rng)[:2])
