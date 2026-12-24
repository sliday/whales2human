import sys,os; sys.path.insert(0,'.')
import numpy as np
from bcd import *
rng=np.random.default_rng(11)
cut=2392*288
for v in [('aug_loso',.7,20),('sqrt_loso',0,20),('aug_loso',.8,20)]:
    print('=====',v); lab={s:labels(s,*v) for s in S}; nn={s:np.load(f'{s}_n.npy') for s in S}
    V=visits(*v,relabel=lab)
    # 1 profile from start and end
    F=np.full((len(V),12),np.nan);L=F.copy();cF=F.copy();cL=F.copy(); und=np.zeros((len(V),2))
    for r,(si,wk,f,l,ns,nl,a,b) in enumerate(V):
        q=lab[S[si]][0]; i=np.arange(a,b+1); k=i[(q[a:b+1]>=0)&(q[a:b+1]<3)]; m=min(12,len(k)//2); sl=q[k]>0; n=nn[S[si]][k]
        F[r,:m]=sl[:m]; L[r,:m]=sl[::-1][:m]; cF[r,:m]=n[:m]; cL[r,:m]=n[::-1][:m]
        und[r]=(q[a-6:a]==3).sum(),(q[b+1:b+7]==3).sum()
    print('slow share by labelled slot from start',np.round(np.nanmean(F,0),3).tolist()); print('                         from end  ',np.round(np.nanmean(L,0),3).tolist())
    print('median clicks from start',np.nanmedian(cF,0).tolist(),'from end',np.nanmedian(cL,0).tolist(),'undecided slots in 30 min outside: before',und[:,0].mean().round(3),'after',und[:,1].mean().round(3))
    # 2 pauses inside visits: silence = no labelled/undecided slot
    print('pauses inside mostly-small visits: slow share in the three labelled slots after the pause vs before it')
    for lo,hi in ((1,1),(2,3),(4,6),(7,12),(13,24),(25,48)):
        A=[];B=[];W=[];O=[]
        for si,wk,f,l,ns,nl,a,b in V:
            q=lab[S[si]][0][a:b+1]; h=np.flatnonzero(q>=0); g=np.diff(h)-1; dec=(q>=0)&(q<3)
            for j in np.flatnonzero((g>=lo)&(g<=hi)):
                p=h[:j+1]; p=p[dec[p]][-3:]; u=h[j+1:]; u=u[dec[u]][:3]
                if len(p)<3 or len(u)<3: continue
                A.append((q[u]>0).mean()); B.append((q[p]>0).mean()); W.append(si*10000+wk)
        A=np.array(A);B=np.array(B); print(f'   pause {lo*5}-{hi*5} min n={len(A)} after {A.mean():.3f} before {B.mean():.3f} only after {((A>0)&(B==0)).sum()} only before {((B>0)&(A==0)).sum()} p {flip(A-B,np.array(W),rng):.4f}')
    # 3 what lies in the gap for C episodes
    R=rowsC(*v,relabel=lab)
    for g in (0,6,12):
        for nm,x,y in (('after-only',3,2),('before-only',2,3)):
            r=R[(R[:,x]<999)&(R[:,x]>=g)&(R[:,y]==999)]; sil=[];ncl=[];own=[];small=[];dur=[];vis=0
            for si,wk,bb,aa,a,b,c in r:
                d=[bb,aa][x-2]; q=lab[S[si]][0]; 
                gp=q[b+1:b+1+d] if x==3 else q[a-d:a]; sil.append((gp<0).mean() if d else np.nan); w=q[b+1:b+49] if x==3 else q[a-48:a]; small.append((w==0).sum()); dur.append(b-a+1)
                vis+=bool(((V[:,0]==si)&(V[:,6]<=b)&(V[:,7]>=a)).any())
            print(f'   C gap>={g*5} {nm}: n {len(r)} median gap {np.median(r[:,x])*5 if len(r) else 0:.0f} min, silent share of the gap {np.nanmean(sil):.2f}, small slots in 4 h median {np.median(small):.0f} mean {np.mean(small):.1f}, slow episode slots called slow median {np.median(r[:,6]):.0f}, span median {np.median(dur)*5:.0f} min; inside a D visit {vis}')
