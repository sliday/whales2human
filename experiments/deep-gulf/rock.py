"""Click trains of single whales on one bottom hydrophone: pace and pulse spacing."""
import subprocess, sys
import numpy as np
from numba import njit
from scipy import signal
FS=197368
SOS=signal.butter(4,[4000,20000],'band',fs=FS,output='sos').astype(np.float32)
def decode(b):
    r=subprocess.run(['ffmpeg','-v','quiet','-i','pipe:0','-f','f32le','-ac','1','pipe:1'],input=b,capture_output=True).stdout
    return np.frombuffer(r,np.float32)
def clicks(x,thr=14.0):
    """times (s), level over the background (dB) and band-passed sound"""
    y=signal.sosfilt(SOS,x).astype(np.float32); p=y*y; n=len(p)//100*100                 # bins of 0.5 ms
    e=p[:n].reshape(-1,100).mean(1); e=np.convolve(e,[.25,.5,.25],'same')
    m=4000; k=len(e)//m*m; b=np.median(e[:k].reshape(-1,m),1); b=np.interp(np.arange(len(e)),np.arange(len(b))*m+m/2,b)+1e-20
    s=10*np.log10(e/b); q,_=signal.find_peaks(s,height=thr,distance=60)                    # 30 ms apart or more
    return q*100/FS,s[q],10*np.log10(np.median(b)),y
@njit(cache=True)
def chain(t,a,used,lo=0.30,hi=2.2,tol=0.13,da=7.0):
    """longest chain of clicks with slowly changing intervals and levels; a missed click breaks nothing if the gap is two intervals"""
    n=len(t);
    first=np.zeros(n+1,np.int64); I=[]; J=[]
    for j in range(n):
        first[j]=len(I)
        if used[j]: continue
        i=j-1
        while i>=0 and t[j]-t[i]<=hi:
            if not used[i] and t[j]-t[i]>=lo and abs(a[j]-a[i])<=da: I.append(i); J.append(j)
            i-=1
    first[n]=len(I); m=len(I); sc=np.zeros(m); bk=np.full(m,-1)
    top=0.0; at=-1
    for e in range(m):
        i=I[e]; g=t[J[e]]-t[i]; b=1.0
        for h in range(first[i],first[i+1]):
            g0=t[i]-t[I[h]]; r=abs(np.log(g/g0)); s=-1.0
            if r<tol: s=sc[h]+1-3*r-abs(a[J[e]]-a[i])/20
            else:
                r2=abs(np.log(g/g0/2)); r3=abs(np.log(2*g/g0))
                if r2<tol*.7 or r3<tol*.7: s=sc[h]+0.1-3*min(r2,r3)
            if s>b: b=s; bk[e]=h
        sc[e]=b
        if b>top: top=b; at=e
    out=[0]; out.pop(); last=0
    e=at
    while e>=0:
        out.append(J[e]); last=I[e]; e=bk[e]
    if len(out): out.append(last)
    return np.array(out[::-1]),top
W=np.concatenate([np.hanning(200)[:100],np.ones(1500),np.hanning(1200)[600:]]).astype(np.float32)    # 0.5 ms rise, 7.6 ms flat, 3 ms fall
NF=8192
_f=np.fft.rfftfreq(NF,1/FS); BAND=(_f>4000)&(_f<24000)
def spacing(y,t):
    """whitened autocorrelation of every click, envelope, 0 to 9 ms"""
    out=[0]; out.pop(); last=0
    for u in t:
        c=int(u*FS); 
        if c<600 or c+3000>len(y): continue
        c+=np.argmax(abs(y[c-200:c+300]))-200
        if c<400 or c+3000>len(y): continue
        z=y[c-300:c-300+len(W)]*W; P=abs(np.fft.rfft(z,NF))**2; P=np.where(BAND,P/(np.convolve(P,np.ones(75)/75,'same')+1e-30),0)
        a=np.fft.irfft(P-np.where(BAND,P[BAND].mean(),0)); h=abs(signal.hilbert(a[:2048])); out.append(h[:1780]/P[BAND].sum()*NF)
    return np.array(out)
def ipi(A,lo=1.7,hi=8.5):
    """spacing (ms) by the mean of all clicks, height over the spread of the rest, and by each half"""
    i0,i1=int(lo*FS/1e3),int(hi*FS/1e3)
    def one(m):
        z=m[i0:i1]; z=np.convolve(z,np.ones(7)/7,'same'); k=np.argmax(z); base=np.median(z); return (k+i0)/FS*1e3,(z[k]-base)/(1.4826*np.median(abs(z-base))+1e-12)
    v,s=one(A.mean(0)); h=len(A)//2; return v,s,one(A[:h].mean(0))[0],one(A[h:].mean(0))[0]
def trains(x,least=14,most=6,keep=None):
    t,a,noise,y=clicks(x); R=[]; used=np.zeros(len(t),np.bool_)
    if keep is not None: keep['t'],keep['a'],keep['chains'],keep['stacks']=t.astype(np.float32),a.astype(np.float32),[],[]
    if len(t)<least or len(t)>3000: return R,len(t),noise
    for _ in range(most):
        c,top=chain(t,a,used)
        if len(c)<least: break
        used[c]=True; g=np.diff(t[c]); med=np.median(g); one=g[(g<1.5*med)]
        A=spacing(y,t[c])
        if len(A)<least: continue
        if keep is not None: h=len(A)//2; keep['chains'].append(c.astype(np.int16)); keep['stacks'].append(np.stack([A[:h].mean(0),A[h:].mean(0)]).astype(np.float16))
        v,s,h1,h2=ipi(A); jit=np.median(abs(np.diff(np.log(one)))) if len(one)>3 else 9
        R.append((t[c[0]],t[c[-1]],len(c),med,jit,np.median(a[c]),v,s,h1,h2,((t>=t[c[0]])&(t<=t[c[-1]])).sum()))
    return R,len(t),noise
if __name__=='__main__':
    import glob,time
    for p in sorted(glob.glob('seg/*.flac')):
        t0=time.time(); x=decode(open(p,'rb').read()); t1=time.time(); R,n,noise=trains(x)
        if n>10: print(p[4:-5],f'{len(x)/FS:.0f}s decode {t1-t0:.1f} rest {time.time()-t1:.1f}',n,'clicks')
        for r in R: print('    %5.1f-%5.1f  %3d clicks  pace %.3f jitter %.3f level %.0f  spacing %.2f (%.1f)  halves %.2f %.2f  all clicks meanwhile %d'%r)
