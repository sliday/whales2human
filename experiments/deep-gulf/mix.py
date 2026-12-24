"""Lay the clicks of a file with one whale over a crowded file of another day: is its train found again with its pace?"""
import pickle,glob,numpy as np
from rock import chain
from datetime import datetime
import re


def when(f):
    m = re.search(r"_(\d{8})_(\d{6})Z", f)
    return (datetime.strptime(m[1] + m[2], "%Y%m%d%H%M%S") - datetime(2018, 1, 1)).total_seconds() / 3600


Q=[q for p in sorted(glob.glob('FOLDER/dep01_s6/*.pkl')) for q in pickle.load(open(p,'rb')) if 'error' not in q and q['seconds']>90]
solo=[(q,r,c) for q in Q for r,c in zip(q['trains'],q['chains']) if r[2]>=30 and r[4]<.045 and r[2]>.7*r[10] and len(q['trains'])<=1]
crowd=[q for q in Q if 100<q['clicks']<1500]; print(len(solo),'single trains,',len(crowd),'crowded files')
rng=np.random.default_rng(0); O=[]
def clean(t,a,least=25,jit=.045,most=6):
    used=np.zeros(len(t),np.bool_); o=[]
    for _ in range(most):
        c,_t=chain(t,a,used)
        if len(c)<14: break
        used[c]=True; g=np.diff(t[c]); m=np.median(g); one=g[g<1.5*m]
        if len(c)>=least and len(one)>3 and np.median(abs(np.diff(np.log(one))))<jit: o.append((c,m))
    return o
for _ in range(400):
    q,r,c=solo[rng.integers(len(solo))]; k=crowd[rng.integers(len(crowd))]
    if abs(when(q['file'])-when(k['file']))<48: continue
    d=k['noise']-q['noise']; ta,aa=q['t'][c].astype(float),q['a'][c].astype(float)-0*d
    t=np.r_[ta,k['t']].astype(float); a=np.r_[aa,k['a']].astype(float); own=np.r_[np.ones(len(ta),bool),np.zeros(len(k['t']),bool)]
    near=np.zeros(len(t),bool); s=np.argsort(t); t,a,own=t[s],a[s],own[s]
    # clicks closer than 30 ms: only the louder is heard
    keep=np.ones(len(t),bool)
    for i in range(1,len(t)):
        if t[i]-t[i-1]<.03: keep[i if a[i]<a[i-1] else i-1]=False
    t,a,own=t[keep],a[keep],own[keep]
    C=clean(t,a); best=max(C,key=lambda x:own[x[0]].sum(),default=None)
    if best is None or own[best[0]].sum()<10: O.append((k['clicks'],r[2],0,np.nan,r[3],np.nan)); continue
    O.append((k['clicks'],r[2],own[best[0]].sum()/len(best[0]),best[1],r[3],own[best[0]].sum()/own.sum()))
O=np.array(O)
for lo,hi in ((100,200),(200,400),(400,800),(800,1500)):
    m=(O[:,0]>=lo)&(O[:,0]<hi); b=O[m]; f=b[:,2]>0; g=b[f]; pure=g[:,2]>.8
    print(f'{lo}-{hi} foreign clicks: {m.sum()} tries, found {f.mean():.0%}, train pure to 80% in {pure.mean():.0%}; error of pace (log) median {np.median(abs(np.log(g[:,3]/g[:,4]))):.3f}, over 0.1 in {(abs(np.log(g[:,3]/g[:,4]))>.1).mean():.0%}; pure ones over 0.1 in {(abs(np.log(g[pure,3]/g[pure,4]))>.1).mean():.0%}')
# trains made of nobody: every click of a crowded file moved at random by up to a second
n0=n1=0; P0=[];P1=[]
for k in rng.permutation(len(crowd))[:200]:
    q=crowd[k]; t=q['t'].astype(float); a=q['a'].astype(float); n1+=len(clean(t,a)); s=np.sort(t+rng.uniform(-1,1,len(t))); C=clean(s,a); n0+=len(C); P0+=[m for _,m in C]; P1+=[m for _,m in clean(t,a)]
print('clean trains in 200 crowded files',n1,'and with every click moved at random',n0,np.histogram(P0,[.3,.4,.5,.6,.8,1.2,2.2])[0],np.histogram(P1,[.3,.4,.5,.6,.8,1.2,2.2])[0])
