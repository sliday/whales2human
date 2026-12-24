"""After the score: net turn of whole bottoms of deep dives, seen from above. Usage: circle.py DIR   (plus is to the right, clockwise)"""
import glob, itertools, sys
import numpy as np, scipy.signal as sg
rng=np.random.default_rng(1)
def fl(u):
    u=np.array(u); z=(np.array(list(itertools.product((1,-1),repeat=len(u)))) if len(u)<18 else rng.choice([-1,1],(40000,len(u))))@u; return np.mean(np.abs(z)>=abs(u.sum())-1e-9)
A,B,C={}, {}, {}
for f in sorted(glob.glob(sys.argv[1]+'/oo*.npz')):
    t=f.split('/oo')[1][:7]
    if t=='11_224b': continue
    m=np.load(f); z=m['p'].astype(float); r=np.degrees(m['roll'].astype(float)); lo=lambda x: sg.sosfiltfilt(sg.butter(2,.2,fs=5,output='sos'),np.nan_to_num(x.astype(float)),axis=0)
    a,b=lo(m['Aw']),lo(m['Mw']); u=a/np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-9); n=b-(b*u).sum(1,keepdims=True)*u; q=np.degrees(np.arcsin(np.clip(u[:,0],-1,1)))
    h=np.degrees(np.unwrap(np.arctan2(n[:,2]*u[:,1]-n[:,1]*u[:,2],n[:,0]))); d=np.diff(np.r_[0,(z>.5).astype(int),0])
    for x,y in zip(np.flatnonzero(d==1),np.flatnonzero(d==-1)):
        if z[x:y].max()<60: continue
        k=np.flatnonzero(z[x:y]>.85*z[x:y].max())+x; i=slice(k[0],k[-1]+1)
        if k[-1]-k[0]<150 or np.mean(np.abs(q[i])>60)>.05: continue
        net=h[k[-1]]-h[k[0]]; A.setdefault(t,[]).append(net/((k[-1]-k[0])/5)); B.setdefault(t,[]).append(net/360); s=(np.abs(r[i])>45)&(np.abs(r[i])<135); C.setdefault(t,[]).append((s&(r[i]<0)).mean()-(s&(r[i]>0)).mean())
k=[t for t in A if len(A[t])>=2]
x=[np.mean(A[t]) for t in k]; print(len(k),'tags',sum(len(A[t]) for t in k),'dives; net turn of the bottom %+.2f degrees a second, to the left on %d, p %.4f'%(np.mean(x),sum(e<0 for e in x),fl(x)),{t:round(float(e),1) for t,e in zip(k,x)})
b=np.concatenate([B[t] for t in k]); print('turns a bottom: median %+.2f, more than one full turn to the left %d, to the right %d of %d'%(np.median(b),(b<-1).sum(),(b>1).sum(),len(b)))
c=np.concatenate([C[t] for t in k]); a=np.concatenate([A[t] for t in k]); print('net turn against (right side - left side) time, over dives r %+.2f'%np.corrcoef(c,a)[0,1])
