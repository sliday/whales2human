import sys,os; sys.path.insert(0,'.')
import numpy as np
from bcd import *; from dep import deps
rng=np.random.default_rng(21); cut=2392*288; D=deps()
nn={s:np.load(f'{s}_n.npy') for s in S}
print('--- detector change: clicks per recorded day, ours and the hand set')
for s in S:
    x=np.load(f'{s}.npz')['x']; xs=(x[:,0]//300).astype(int); m=np.zeros(N); k=xs<N; m[xs[k]]=x[k,1]; z=np.load(f'{s}_lab.npz'); rec=z['rec']; hand=z['hand']
    for d,st,en in D:
        if d[:2]!=s or int(d[2:])<8: continue
        i=np.arange(int(st//300)+1,min(int(en//300),N-1)); i=i[rec[i]]
        print('  ',d,'ours/day %.0f'%(nn[s][i].mean()*288),'hand set/day %.0f'%(m[i].mean()*288),'share of slots >=20 ours %.3f'%(nn[s][i]>=20).mean(),'any hand clicks %.3f'%(m[i]>0).mean(),'hand flagged small slots with <20 ours %.3f'%(nn[s][i][hand[i]==0]<20).mean())
for v in [('aug_loso',.7,20),('sqrt_loso',0,20),('aug_loso',.8,20)]:
    print('=====',v); lab={s:labels(s,*v) for s in S}; V=visits(*v,relabel=lab); R=rowsC(*v,relabel=lab)
    # a hour of day
    ef=[];el=[]
    tab={}
    for s in S:
        q,rec=lab[s]; ok=(q>=0)&(q<3)&rec; h=np.arange(N)%288//12; tab[s]=np.bincount(h[ok],weights=(q[ok]>0),minlength=24)/np.bincount(h[ok],minlength=24)
    for si,wk,f,l,ns,nl,a,b in V: ef.append(tab[S[si]][a%288//12]); el.append(tab[S[si]][b%288//12])
    print('hour of day alone expects first %.4f last %.4f'%(np.mean(ef),np.mean(el)))
    # b strongest deployments removed
    span={d+str(int(st)):(S.index(d[:2]),st/300,en/300) for d,st,en in D}
    def excl(X,c,names):
        k=np.ones(len(X),bool)
        for d,st,en in D:
            if d in names: k&=~((X[:,0]==S.index(d[:2]))&(X[:,c]>=st/300)&(X[:,c]<en/300))
        return X[k]
    for names in (['GC10'],['MC10'],['GC10','MC10'],['GC10','MC10','MC06']):
        r=excl(R,4,names); w=excl(V,6,names); d=sumD(w,rng); print('without',names,'C0/30/60',[countC(r,g,rng) for g in (0,6,12)],'D first/last',d['first3'],d['last3'],d['p_share'],'only',d['only_first'],d['only_last'],d['p'])
    # year
    print('C0 by year',[(2010+y,countC(R[(R[:,4]//288//365.25).astype(int)==y],0,rng)[:2]) for y in range(8)])
    # d remove edges
    for m in (3,6,12):
        lb={s:(lab[s][0].copy(),lab[s][1]) for s in S}
        for si,wk,f,l,ns,nl,a,b in V:
            q=lb[S[si]][0]; i=np.arange(a,b+1); k=i[(q[a:b+1]>=0)&(q[a:b+1]<3)]
            for w in (k[:m],k[-m:]): w=w[q[w]>0]; q[w]=3
        r=rowsC(*v,relabel=lb); print(f'slow labels in first/last {m} labelled slots of group visits taken out: episodes',len(r),'C0/30/60',[countC(r,g,rng) for g in (0,6,12)])
    # C in/out of D visits
    ins=np.array([((V[:,0]==r[0])&(V[:,6]<=r[5])&(V[:,7]>=r[4])).any() for r in R]); print('C inside D visits',[countC(R[ins],g,rng) for g in (0,6,12)],'outside',[countC(R[~ins],g,rng) for g in (0,6,12)])
    # g visit start minus internal pause asymmetry, strict silence
    def pauses(lo,hi,strict):
        o=[]
        for si,wk,f,l,ns,nl,a,b in V:
            q=lab[S[si]][0][a:b+1]; n=nn[S[si]][a:b+1]; h=np.flatnonzero(n>2) if strict else np.flatnonzero(q>=0); g=np.diff(h)-1; dec=(q>=0)&(q<3); di=np.flatnonzero(dec)
            for j in np.flatnonzero((g>=lo)&(g<=hi)):
                p=di[di<=h[j]][-3:]; u=di[di>=h[j+1]][:3]
                if len(p)<3 or len(u)<3 or p[-1]<h[j]-3 or u[0]>h[j+1]+3: continue
                o.append((si*10000+wk,(q[u]>0).mean(),(q[p]>0).mean()))
        return np.array(o)
    vs=np.c_[V[:,0]*10000+V[:,1],V[:,2]/3,V[:,3]/3]
    for strict in (False,True):
        for lo,hi in ((2,12),(13,48)):
            o=pauses(lo,hi,strict); u=np.unique(np.r_[o[:,0],vs[:,0]]); f=lambda X:(np.bincount(np.searchsorted(u,X[:,0]),weights=X[:,1]-X[:,2],minlength=len(u)),np.bincount(np.searchsorted(u,X[:,0]),minlength=len(u)))
            a,na=f(o); c,nc=f(vs); k=rng.integers(0,len(u),(4000,len(u))); x=a[k].sum(1)/na[k].sum(1); y=c[k].sum(1)/nc[k].sum(1)
            print('strict' if strict else 'loose',f'pauses {lo*5}-{hi*5} min n={len(o)} after-before {a.sum()/na.sum():+.4f} CI',np.round(np.quantile(x,[.025,.975]),4).tolist(),'visit start-end %+.4f CI'%(c.sum()/nc.sum()),np.round(np.quantile(y,[.025,.975]),4).tolist(),'difference CI',np.round(np.quantile(y-x,[.025,.975]),4).tolist())
