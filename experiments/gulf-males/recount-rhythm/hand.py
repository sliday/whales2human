import sys,os; sys.path.insert(0,'.')
import numpy as np
from bcd import *
rng=np.random.default_rng(31); cut=2392*288
# hand flags incl. double-flagged slots: small present / slow present
hs={}
for s in S:
    x=np.load(f'{s}.npz')['x']; xs=(x[:,0]//300).astype(int); k=xs<N; f=np.nan_to_num(x[k,3:]); sm=np.zeros(N,bool); sl=sm.copy(); cn=np.zeros(N); sm[xs[k]]=f[:,0]>0; sl[xs[k]]=(f[:,1:]>0).any(1); cn[xs[k]]=x[k,1]; hs[s]=(sm,sl,cn)
for v in [('aug_loso',.7,20),('sqrt_loso',0,20)]:
    print('=====',v); lab={s:labels(s,*v) for s in S}; R=rowsC(*v,relabel=lab); V=visits(*v,relabel=lab)
    for nm,rg in (('all',np.ones(len(R),bool)),('GC10',(R[:,0]==0)&(R[:,4]>=cut)),('rest',~((R[:,0]==0)&(R[:,4]>=cut)))):
        for g in (0,6,12):
            for typ,x,y in (('after-only',3,2),('before-only',2,3)):
                r=R[rg&(R[:,x]<999)&(R[:,x]>=g)&(R[:,y]==999)]; c=np.zeros(5)
                for si,wk,bb,aa,a,b,n in r:
                    sm,sl,cn=hs[S[si]]; q=lab[S[si]][0]; pre=slice(a-48,a); post=slice(b+1,b+49); empty,full=(pre,post) if x==3 else (post,pre)
                    sw=np.flatnonzero((q[a:b+1]>0)&(q[a:b+1]<3))+a; d=[bb,aa][x-2]; gap=slice(b+1,b+1+d) if x==3 else slice(a-d,a)
                    c+= [sm[empty].any(), (cn[empty]>0).any(), sm[sw].mean()>.5, sl[sw].mean()>.5, sm[gap].any()]
                print(f'{nm:5s} gap>={g*5:2d} {typ:11s} n={len(r):3d}: hand flags hear small on the "empty" side in {int(c[0])}, any hand clicks there {int(c[1])}; hand calls most of our slow slots small in {int(c[2])}, slow in {int(c[3])}; hand hears small inside the gap in {int(c[4])}')
    # purge: require hand set also silent of small on the empty side and gap, and slow confirmed
    A=[];B=[]
    for g in (0,6,12):
        a=b_=0; dd=[];ww=[]
        for si,wk,bb,aa,s0,e0,n in R:
            sm,sl,cn=hs[S[si]]; q=lab[S[si]][0]; sb=sm[s0-48:s0]|(q[s0-48:s0]==0); sa=sm[e0+1:e0+49]|(q[e0+1:e0+49]==0); fb=np.flatnonzero(sb[::-1]); fa=np.flatnonzero(sa); fb=fb[0] if len(fb) else 999; fa=fa[0] if len(fa) else 999
            u=int(fa<999 and fa>=g and fb==999); w=int(fb<999 and fb>=g and fa==999); a+=u;b_+=w; dd.append(u-w); ww.append(si*10000+wk)
        print('small = ours OR hand: gap>=',g*5,a,b_,'p',round(flip(np.array(dd,float),np.array(ww),rng),4))
# hand flags alone
lb={}
for s in S:
    sm,sl,cn=hs[s]; q=np.full(N,-1); q[sm]=0; q[sl&~sm]=1; lb[s]=(q,lab[s][1])
R=rowsC(None,0,0,relabel=lb); V=visits(None,0,0,relabel=lb)
print('hand flags alone: episodes',len(R),'C',[countC(R,g,rng) for g in (0,6,12)],'D',sumD(V,rng))
k=(R[:,0]==0)&(R[:,4]>=cut); print('  GC10',[countC(R[k],g,rng) for g in (0,6,12)],'rest',[countC(R[~k],g,rng) for g in (0,6,12)])
w=(V[:,0]==0)&(V[:,6]>=cut); print('  D GC10',sumD(V[w],rng)); print('  D rest',sumD(V[~w],rng))
