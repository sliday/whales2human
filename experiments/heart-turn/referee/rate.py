import sys; sys.path.insert(0,'.')
import lib; from lib import *
FF=np.arange(7,25.001,.05)
def sc(lag,c):
    P=60/FF; g=lambda x:np.interp(np.minimum(x,lag[-1]),lag,c)
    return g(P)+.5*g(2*P)-.6*g(P/2)-.4*g(1.5*P)
def block(f,a,b,W=40.,ref=None,lim=.3):
    """rate in [a,b] s using only windows inside the block; score max"""
    a=max(a,0);b=min(b,len(f)/fs); 
    if b-a<29.5: return np.nan,np.nan
    W=min(W,b-a-.1); x=f[int(a*fs):int(b*fs)]; T,l,C=acg(x,W,5.); s=sc(l,C.mean(0))
    if ref: s=np.where(np.abs(np.log(FF/ref))<lim,s,-9)
    i=s.argmax(); return FF[i],s[i]
def ref_rate(f):
    T,l,C=acg(f,50.,5.); return FF[sc(l,C.mean(0)).argmax()]
BL=[(-240,-120),(-120,0),(0,120),(120,240),(240,360),(360,480)]
def blocks(f,t1,t2,bl=BL,**k):
    ref=ref_rate(f); out=[]
    for a,b in bl:
        o=t1 if b<=0 else t2; out.append(block(f,o+a,o+b,ref=ref,**k)[0] if o+a>-30 and o+a<len(f)/fs-60 else np.nan)
    return np.array(out),ref
