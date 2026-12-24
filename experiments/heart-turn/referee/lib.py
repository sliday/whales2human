import numpy as np, scipy.io as sio
from scipy.signal import butter,sosfiltfilt
import os
D=os.environ['S06']+'/'
FN={'078a':'sw15_078a','085a':'sw15_085a','090a':'sw15_090a','114a':'sw14_114a','078b':'sw15_078b','100a':'sw15_100a'}
R={'078a':[(4039,1040),(5667,986),(7292,903)],'085a':[(5839,929),(7282,694),(15190,579),(16251,543)],'090a':[(13494,1130),(15104,987),(16542,964),(18086,1127),(19728,809)],'114a':[(6263,1028)],'078b':[(4506,1168),(6366,1013),(8561,603)],'100a':[(4065,1176),(5741,782),(13440,1459),(15487,1114),(17188,1166),(19070,1102)]}
TURNERS=['078a','085a','090a']; fs=10.
_c={}
def tag(k):
    if k not in _c:
        m=sio.loadmat(D+FN[k]+'prh10.mat'); d={q:np.nan_to_num(m[q].astype(float).squeeze()) for q in ('Aw','Mw','p','pitch','roll','head')}
        _c[k]=d
    return _c[k]
def rests(turn=None):
    out=[]
    for k in R:
        for j,(s,L) in enumerate(R[k]):
            if turn is None or (k in TURNERS)==turn: out.append((k,j,s,L))
    return out
def seg(k,s,L,pad=0):
    a=int(max(0,(s-pad)*fs)); b=int((s+L+pad)*fs); d=tag(k); return {q:v[a:b] for q,v in d.items()}
def turn_time(k,s,L):
    """returns zero crossing, start and end (pitch leaves/enters 10deg of plateau) in s from rest start"""
    q=np.degrees(seg(k,s,L)['pitch']); t=np.arange(len(q))/fs
    z=np.where((q[:-1]<0)&(q[1:]>=0)&(t[:-1]>60))[0][0]
    pre=np.median(q[max(0,z-1500):z-300]); post=np.median(q[z+300:z+1500])
    i=z
    while q[i]>pre+10: i-=1
    j=z
    while q[j]<post-10: j+=1
    return t[z],t[i],t[j]
def bp(x,lo,hi,o=4):
    return sosfiltfilt(butter(o,[lo,hi],'band',fs=fs,output='sos'),x,axis=0)
def env(A,lo=1.,hi=4.6,axes=(0,1,2)):
    y=bp(A,lo,hi)[:,list(axes)]
    e=np.sqrt((y**2).sum(1))
    return y,e
def feat(e):
    """robust envelope feature: log amplitude, smoothed .5 s, local mean/scale over 30 s removed, clipped"""
    k=np.hanning(7);k/=k.sum()
    l=np.log(np.convolve(e**2,k,'same')+1e-12)/2
    from scipy.ndimage import uniform_filter1d as u
    m=u(l,150); l=l-m; sd=np.sqrt(u(l**2,600)); return np.clip(l/sd,-3,3)
F=np.arange(7,25.01,.25) # bpm
def acg(f,W=50.,step=5.,maxlag=12.):
    """windowed normalised autocorr. returns centre times, lags(s), matrix"""
    n=int(W*fs); L=int(maxlag*fs); T=[];C=[]
    w=np.hanning(n+2)[1:-1]
    for a in range(0,len(f)-n+1,int(step*fs)):
        x=f[a:a+n]; x=(x-np.average(x,weights=w))*np.sqrt(w)
        X=np.fft.rfft(x,2048*2 if n<2000 else 16384); c=np.fft.irfft(np.abs(X)**2)[:L+1]
        ww=np.fft.irfft(np.abs(np.fft.rfft(np.sqrt(w),2048*2 if n<2000 else 16384))**2)[:L+1]
        C.append(c/c[0]/(ww/ww[0])); T.append((a+n/2)/fs)
    return np.array(T),np.arange(L+1)/fs,np.array(C)
def score(lag,C):
    """beat score at rate F: mean of autocorr at T and 2T minus at T/2 and 1.5T (rejects subharmonic)"""
    P=60/F; g=lambda x:np.array([np.interp(x,lag,c) for c in C])
    return (g(P)+.5*g(np.minimum(2*P,lag[-1]))-.6*g(P/2)-.4*g(np.minimum(1.5*P,lag[-1])))
def viterbi(S,step=5.,beta=8.,sig=.5):
    """max path; penalty (dF/sig)^2/2 per step, score scaled by beta"""
    n,m=S.shape; pen=.5*((F[:,None]-F[None])/sig)**2; V=beta*S[0]; B=np.zeros((n,m),int)
    for i in range(1,n):
        Q=V[:,None]-pen; B[i]=Q.argmax(0); V=Q.max(0)+beta*S[i]
    p=[V.argmax()]
    for i in range(n-1,0,-1): p.append(B[i][p[-1]])
    return F[np.array(p[::-1])]
def track(A,W=50.,step=5.,mask=None,**k):
    y,e=env(A,**k); f=feat(e)
    if mask is not None: f=np.where(mask,0,f)
    T,l,C=acg(f,W,step); S=score(l,C); r=viterbi(S,step)
    return T,r,S,l,C
