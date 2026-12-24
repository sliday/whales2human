exec(open('rate.py').read())
from numpy.linalg import lstsq
V={'base':{},'x':dict(axes=(0,)),'y':dict(axes=(1,)),'z':dict(axes=(2,)),'1-2Hz':dict(hi=2.),'2-4.6Hz':dict(lo=2.)}
tab={v:[] for v in V}; ITS=[]; PL=[]
for k,j,s,L in rests(True):
    A=seg(k,s,L)['Aw']; z,t1,t2=turn_time(k,s,L); 
    for v,kw in V.items():
        b,ref=blocks(feat(env(A,**kw)[1]),t1,t2,BL[1:4]); tab[v].append((b[1]-b[0],b[2]-b[0],ref))
    f=feat(env(A)[1]); ref=ref_rate(f)
    # interrupted time series: 40 s blocks, linear pre trend extrapolated 
    pre=[(-(i+.5)*40,block(f,t1-40*(i+1),t1-40*i,ref=ref)[0]) for i in range(int(min(6,(t1-20)//40)))]; post=[((i+.5)*40,block(f,t2+40*i,t2+40*(i+1),ref=ref)[0]) for i in range(int(min(9,(L-20-t2)//40)))]
    x=np.array(pre+post); st=(x[:,0]>0)*1.; M=np.c_[np.ones(len(x)),st,x[:,0]/60*(1-st),x[:,0]/60*st]; c,*_=lstsq(M,x[:,1],rcond=None)
    M2=np.c_[np.ones(len(x)),st,x[:,0]/60]; c2,*_=lstsq(M2,x[:,1],rcond=None)
    # placebo within rest: same 2-min/2-min step with 40 s gap at times away from the turn
    p=[]
    for (a,b) in ((20,t1),(t2+60,L-20)):
        for t0 in np.arange(a+120,b-160,60): p.append((k,s,block(f,t0+40,t0+160,ref=ref)[0]-block(f,t0-120,t0,ref=ref)[0], t0<t1))
    PL+=p; ITS.append((*c,*c2)); print(k,s,'ITS jump at turn',round(c[1],2),'pre slope/min',round(c[2],2),'post slope/min',round(c[3],2),'| common slope jump',round(c2[1],2),'| placebo within pre',np.round([q[2] for q in p if q[3]],2),'post',np.round([q[2] for q in p if not q[3]],2),flush=True)
ITS=np.array(ITS); print('ITS mean/sem',np.round(ITS.mean(0),2),np.round(ITS.std(0,ddof=1)/12**.5,2))
q=np.array([x[2] for x in PL if not x[3]]); print('within-rest post placebo n',len(q),'mean',q.mean().round(2),'sd',q.std().round(2),'max',q.max().round(2)); q=np.array([x[2] for x in PL if x[3]]); print('pre placebo n',len(q),'mean',q.mean().round(2) if len(q) else '', 'max',q.max().round(2) if len(q) else '')
for v,x in tab.items(): x=np.array(x); print(v,'steps',np.round(x[:,0],1),'mean',np.round(np.nanmean(x[:,0]),2),'med',np.round(np.nanmedian(x[:,0]),2),'later',np.round(np.nanmedian(x[:,1]),2))
