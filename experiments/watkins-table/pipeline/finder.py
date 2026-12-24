"""Coda candidates by RULE.md. finder.scan(x, fs) -> clicks, candidates."""
import numpy as np
from rhythm import rhythm
from scipy.signal import butter,sosfiltfilt,find_peaks
from scipy.ndimage import median_filter,uniform_filter1d
def bands(fs): return [(1200,min(4500,.45*fs))]+([(3000,min(15000,.45*fs))] if fs>=30000 else [])
def envelope(x,fs,lo,hi):
    y=sosfiltfilt(butter(4,(lo,hi),'bandpass',fs=fs,output='sos'),x)**2
    e=np.sqrt(np.maximum(uniform_filter1d(y,max(1,int(fs*.002))),0)); n=int(len(e)/fs*1000)
    i=np.minimum((np.arange(n+1)*fs/1000).astype(int),len(e)); return np.maximum.reduceat(e,i[:-1]) if n>1 else e
def clicks(x,fs,lo,hi):
    d=envelope(x,fs,lo,hi); b=median_filter(d,min(401,2*(len(d)//2)-1),mode='reflect')+1e-9*(d.max()+1e-12)
    p,_=find_peaks(np.r_[0,d/b,0],height=4,distance=1); p=p-1; keep=[]
    for i in p:
        if d[i]>=d[max(0,i-40):i+41].max() and (not keep or i-keep[-1]>40): keep.append(i)
    p=np.array(keep,int); return p/1000.,20*np.log10(np.maximum(d[p],1e-12)),20*np.log10(d[p]/b[p]),len(d)/1000.
def runs(t,T):
    """Every run obeying the gap rule, as (i, j, closed). t sorted, T cut length."""
    o=[]; n=len(t); g=np.diff(t)
    for i in range(n-2):
        m=0; s=0
        for j in range(i+1,min(n,i+12)):
            m=max(m,g[j-1])
            if m>.5: break
            if j-i<2 or not .12<=t[j]-t[i]<=2.5: continue
            q=1.5*m; L=g[i-1] if i else t[0]; R=g[j] if j<n-1 else T-t[-1]
            if (i and L<q) or (j<n-1 and R<q): continue
            o.append((i,j,bool(L>=q and R>=q)))
    return o
def candidates(t,lv,T):
    C=[]
    for drop in (None,15,10):
        if drop is None: k=np.arange(len(t))
        else: k=np.array([i for i in range(len(t)) if lv[i]>=lv[np.abs(t-t[i])<=2.5].max()-drop],int)
        if len(k)<3: continue
        for i,j,c in runs(t[k],T): C.append(dict(t=t[k][i:j+1],lv=lv[k][i:j+1],closed=c,drop=drop or 0))
    return C
def pick(C):
    C=sorted(C,key=lambda c:(-c['closed'],-len(c['t']),c['drop'])); o=[]
    for c in C:
        if all(c['t'][-1]<k['t'][0] or c['t'][0]>k['t'][-1] for k in o): o.append(c)
    return sorted(o,key=lambda c:c['t'][0])
def scan(x,fs):
    x=x-x.mean(); C=[]; K=[]
    for b,(lo,hi) in enumerate(bands(fs)):
        t,lv,ra,T=clicks(x,fs,lo,hi); K.append((t,lv,ra))
        for c in candidates(t,lv,T): c['band']=b; C.append(c)
    return K,pick(C),len(x)/fs
