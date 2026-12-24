"""After the score: do sperm whales take sides in turn at depth? Usage: sperm_rock.py S06_DIR S06_NEW_DIR

First the share of the right side by tag at the bottom of dives, then how often the next spell (3 s or more) is on the other side.
"""
import glob,re,sys,numpy as np,scipy.io
rng=np.random.default_rng(1); T={}
for f in sorted(glob.glob(sys.argv[1]+'/sw*prh*.mat')+glob.glob(sys.argv[2]+'/sw*prh*.mat')):
    t=re.search(r'sw(\d\d_\d+[a-z])',f)[1]
    if t in('14_106b','14_114b','14_119b'): continue
    m=scipy.io.loadmat(f,variable_names=['roll','pitch','p','fs']); k=int(2*float(m['fs'].squeeze())); r,q=(np.degrees(np.nan_to_num(m[x].ravel()[::k])) for x in('roll','pitch')); z=np.nan_to_num(m['p'].ravel()[::k])
    d=np.diff(np.r_[0,(z>200).astype(int),0]); v=[]
    for a,b in zip(np.flatnonzero(d==1),np.flatnonzero(d==-1)):
        s=(z[a:b]>.6*z[a:b].max())&(np.abs(q[a:b])<60)&(np.abs(r[a:b])>45)&(np.abs(r[a:b])<135)
        if s.sum()>=15: v.append(((r[a:b][s]<0).mean(),s.sum()))
    if len(v)>=4: T[t]=np.array(v)
x=np.array([np.average(v[:,0],weights=v[:,1]) for v in T.values()]); print(len(T),'tags,',sum(map(len,T.values())),'dives; right by tag',dict(zip(T,np.round(100*x).astype(int))))
flat=np.concatenate(list(T.values())); n=[len(v) for v in T.values()]; c=np.cumsum([0]+n)
sp=lambda F: np.std([np.average(F[a:b,0],weights=F[a:b,1]) for a,b in zip(c,c[1:])]); z=[sp(flat[rng.permutation(len(flat))]) for _ in range(5000)]
print('spread %.1f points, dives dealt anew %.1f, p %.4f'%(100*sp(flat),100*np.mean(z),np.mean(np.array(z)>=sp(flat))))
h=np.array([(np.average(v[::2,0],weights=v[::2,1]),np.average(v[1::2,0],weights=v[1::2,1])) for v in T.values()]); r=np.corrcoef(h.T)[0,1]; print('every other dive r %+.2f p %.4f'%(r,np.mean([np.corrcoef(h[:,0],rng.permutation(h[:,1]))[0,1]>=r for _ in range(5000)])))
print('spread of single dives %.0f points'%(100*flat[:,0].std()))

import glob,re,sys,numpy as np,scipy.io
rng=np.random.default_rng(1); al=[]; du=[]; ac=[]; un=[]
for f in sorted(glob.glob(sys.argv[1]+'/sw*prh*.mat')+glob.glob(sys.argv[2]+'/sw*prh*.mat')):
    t=re.search(r'sw(\d\d_\d+[a-z])',f)[1]
    if t in('14_106b','14_114b','14_119b'): continue
    m=scipy.io.loadmat(f,variable_names=['roll','pitch','p','fs']); k=int(float(m['fs'].squeeze())); r,q=(np.degrees(np.nan_to_num(m[x].ravel()[::k])) for x in('roll','pitch')); z=np.nan_to_num(m['p'].ravel()[::k])
    d=np.diff(np.r_[0,(z>200).astype(int),0]); same=tot=0; D=[]; C=[]
    for a,b in zip(np.flatnonzero(d==1),np.flatnonzero(d==-1)):
        ok=(z[a:b]>.6*z[a:b].max())&(np.abs(q[a:b])<60)&(np.abs(r[a:b])>45)&(np.abs(r[a:b])<135); s=np.sign(r[a:b])*ok
        e=np.flatnonzero(np.diff(np.r_[0,s,0])!=0); sp=[(s[x],y-x) for x,y in zip(e,e[1:]) if s[x]!=0 and y-x>=3]
        D+=[y for _,y in sp]; w=[x for x,_ in sp]; same+=sum(x==y for x,y in zip(w,w[1:])); tot+=max(0,len(w)-1)
        x=np.sin(np.radians(r[a:b]))*(np.abs(q[a:b])<60)
        if len(x)>600: x=x-x.mean(); c=np.correlate(x,x,'full')[len(x)-1:][:241]/(x@x); C.append(c)
    if tot>=30: al.append((t,1-same/tot,tot)); du.append(np.median(D)); 
    if C: ac.append(np.mean(C,0))
print('next spell on the other side: mean %.0f%% of %d changes on %d tags; '%(100*np.mean([a for _,a,_ in al]),sum(n for *_,n in al),len(al)),[(t,round(100*a)) for t,a,_ in al]); print('length of a spell median s',np.round(np.median(du),1))
A=np.mean(ac,0); print('autocorrelation of sin(roll) at lags s',{l:round(float(A[l]),2) for l in(5,10,15,20,30,40,50,60,80,100,120,150,180,240)})
