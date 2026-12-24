"""python3 -I doubt.py OUT DATA   Two checks made after check.py failed to repeat the score, so exploratory.
1. Is it the way the spectrum is measured? 2. Is it the way callers are told apart?"""
import sys
from pathlib import Path
import soundfile as sf, xlrd
from scipy.signal import butter, sosfiltfilt, firwin, fftconvolve
code = Path(__file__).with_name("score.py").read_text().split('if __name__=="__main__":')[0]; exec(code)
D = Path(sys.argv[2]) / "Remote"; R = load("Remote"); T = triples(R); f = F["spectrum"]
print("1. the spectrum")
AUD={}
def clicks(rec):
    sh=xlrd.open_workbook(D/(rec+".xls")).sheet_by_index(0); o={}
    for r in range(sh.nrows):
        t=[c for c in sh.row_values(r) if isinstance(c,float) and c>0]
        if len(t)>=3: o[round(t[0],3),len(t)]=t
    return o
CL={r:clicks(r) for r in R}
def spec(rec,c,win,w0,w1,nb,lo,hi,floor,noise,agg,search):
    y,fs=AUD[rec]; t=CL[rec].get((round(c["t"],3),c["n"])); E_=np.geomspace(lo,hi,nb+1); N=4096; f=np.fft.rfftfreq(N,1/fs); L=[];Q=[]
    for x in t:
        i=round(x*fs); a=i-round(.002*fs); b=i+round(search*fs)
        if a<round(.06*fs) or b+round(.02*fs)>len(y): continue
        k=a+int(np.argmax(np.abs(y[a:b]))); n0,n1=round(w0*fs),round(w1*fs); W=dict(hann=np.hanning,black=np.blackman,rect=np.ones)[win](n0+n1)
        P=lambda s:np.abs(np.fft.rfft(y[s:s+n0+n1]*W,N))**2
        B=lambda p:np.array([p[(f>=l)&(f<h)].mean() if ((f>=l)&(f<h)).any() else np.interp((l*h)**.5,f,p) for l,h in zip(E_,E_[1:])])
        L.append(B(P(k-n0))); Q.append(B(np.mean([P(k-round(m*fs)) for m in (.03,.027,.024,.021)],0)))
    if len(L)<3: return None
    L,Q=np.array(L),np.array(Q); q=np.median(Q,0)
    if agg=="dB": d=10*np.log10(np.maximum(L-(q if noise else 0),floor*L)); d-=d.mean(1,keepdims=True); d=np.median(d,0)
    else: p=np.median(L,0); d=10*np.log10(np.maximum(p-(q if noise else 0),floor*p))
    return d-d.mean()
for r in R:
    x,fs=sf.read(D/(r+".WAV"),always_2d=True); AUD[r]=(sosfiltfilt(butter(4,800,"highpass",fs=fs,output="sos"),x.mean(1)),fs)
base=dict(win="hann",w0=.001,w1=.002,nb=24,lo=1500,hi=12000,floor=.1,noise=True,agg="dB",search=.004)
def go(lab,**k):
    o={**base,**k}; C={}
    def g(c):
        key=id(c)
        if key not in C: C[key]=spec(rmap[key],c,**o)
        return C[key]
    rmap={id(t[q]):t["rec"] for t in T for q in("b1","a","b2")}; U=[t for t in T if all(g(t[q]) is not None for q in("b1","a","b2"))]
    e=summary(U,g,draws=999); print(f"{lab:46s} n {len(U)} {e[0]:+.3f} [{e[1]:+.3f},{e[2]:+.3f}] p {reversal(U,g,499):.3f}",flush=True)
go("my measure rebuilt")
for k,v in (("window centred, 4 ms Blackman",dict(win="black",w0=.002,w1=.002)),("centred 3 ms Hann",dict(w0=.0015,w1=.0015)),("2 ms (-.5..+1.5)",dict(w0=.0005,w1=.0015)),("5 ms (-1..+4)",dict(w1=.004)),("10 ms (-1..+9)",dict(w1=.009)),("rectangular",dict(win="rect")),("12 bands",dict(nb=12)),("6 bands",dict(nb=6)),("48 bands",dict(nb=48)),("no noise subtraction",dict(noise=False)),("floor .02",dict(floor=.02)),("power median first",dict(agg="power")),("2-12 kHz",dict(lo=2000)),("1.5-20 kHz",dict(hi=20000)),("3-20 kHz",dict(lo=3000,hi=20000)),("2-8 kHz",dict(lo=2000,hi=8000)),("all of check.py's choices",dict(win="black",w0=.002,w1=.002,nb=12,agg="power"))): go(k,**v)

print("\n2. the callers")
def ipis(rec,cs):
    x,fs=sf.read(D/(rec+".WAV"),always_2d=True); y=fftconvolve(x.mean(1),firwin(801,[1200,22000],fs=fs,pass_zero=False),"same"); lag=np.arange(int(.0018*fs),int(.005*fs))
    for c in cs:
        env=[]; t=np.r_[c["t"],c["t"]+np.cumsum(c["g"])]
        for u in t:
            i=int(u*fs); a=i-int(.002*fs)
            if a<int(.06*fs) or i+int(.02*fs)>len(y): continue
            k=a+int(np.argmax(y[a:i+int(.004*fs)]**2)); e=np.convolve(np.abs(y[k:k+int(.0075*fs)]),np.ones(9)/9,"same"); env.append(e/e.max())
        ac=lambda E:np.array([np.corrcoef(E[:-l],E[l:])[0,1] for l in lag]); one=np.array([lag[np.argmax(ac(e))]/fs*1e3 for e in env]); p=lag[np.argmax(ac(np.mean(env,0)))]/fs*1e3
        c["ipi2"]=p; c["rel2"]=len(env)>=4 and np.mean(np.abs(one-p)<.06)>=.6
for r,cs in R.items(): ipis(r,cs)
A=[c for v in R.values() for c in v if c["snr"]>=10]; both=[c for c in A if c["rel"] and c["rel2"]]
d=np.array([c["ipi2"]-c["ipi"] for c in both]); print("codas",len(A),"reliable: first",sum(c["rel"] for c in A),"second",sum(c["rel2"] for c in A),"both",len(both)); print("the two pulse intervals agree within .05 ms in %.3f, differ by more than .1 ms in %.3f; median difference %.4f ms"%((abs(d)<.05).mean(),(abs(d)>.1).mean(),np.median(d)))
def RR(ip,rel): return {k:[dict(c,ipi=ip(c),rel=rel(c)) for c in v] for k,v in R.items()}
one=triples(R); two=triples(RR(lambda c:c["ipi2"],lambda c:c["rel2"])); agree=lambda c:c["rel"] and c["rel2"] and abs(c["ipi"]-c["ipi2"])<.05
con=triples(RR(lambda c:c["ipi"],agree)); key=lambda t:(t["rec"],t["b1"]["t"],t["a"]["t"],t["b2"]["t"]); K1={key(t) for t in one}; K2={key(t) for t in two}
def L(lab,T):
    if len(T)<8: print(lab,len(T)); return
    e=summary(T,f,draws=1999); print(f"{lab:56s} n {len(T):3d} {e[0]:+.3f} [{e[1]:+.3f},{e[2]:+.3f}] p {reversal(T,f,999):.3f}")
L("first caller rule",one); L("second caller rule, first spectrum",two); L("  in both",[t for t in one if key(t) in K2]); L("  only first",[t for t in one if key(t) not in K2]); L("  only second",[t for t in two if key(t) not in K1]); L("only codas on which the two intervals agree",con)
u=[t for t in one if all(agree(t[q]) for q in("b1","a","b2"))]; L("first rule, all three codas agreed",u); L("first rule, some coda disputed",[t for t in one if not all(agree(t[q]) for q in("b1","a","b2"))])
