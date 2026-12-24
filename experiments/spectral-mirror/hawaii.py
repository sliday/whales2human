"""python3 -I hawaii.py AUDIO [--align | --power]   Callers told apart by direction. See plan-hawaii.md. No flag: the frozen score.
AUDIO holds the needed minutes of NOAA's 2017 towed array (S08) as 96 kHz six-channel WAV."""
import csv,sys
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter,sosfiltfilt
HERE=Path(__file__).resolve().parent; X=HERE.parent; AUDIO=Path(sys.argv[1])
code=(HERE/"score.py").read_text().split('if __name__=="__main__":')[0]; S={"__name__":"score"}; exec(compile(code,"score","exec"),S)
E=np.geomspace(1500,12000,25); N=1024; SAME,DIFF,WAIT,SNR=.3,1.,15.,6.
FILES=defaultdict(dict)
for r in csv.DictReader(open(X/"hawaii-codas-minutes.csv")): FILES[r["encounter"]][float(r["start"])]=r["file"]
PAIR={r["encounter"]:[int(q) for q in r["pair"].split()] for r in csv.DictReader(open(X/"hawaii-codas-encounters.csv"))}
def table(name,keep,first=False):
    """Seconds since midnight; near-join-calls.csv counts from each encounter's first minute."""
    out=defaultdict(list)
    for c in csv.DictReader(open(X/name)):
        if not keep(c): continue
        z=min(FILES[c["encounter"]]) if first else 0.
        out[c["encounter"]].append(dict(t=z+float(c["start"]),end=z+float(c["end"]),d=float(c["delay_ms"]),x=z+float(c["start"])+np.r_[0,np.cumsum([float(g)/1000 for g in c["gaps_ms"].split()])]))
    return {e:sorted(v,key=lambda c:c["t"]) for e,v in out.items()}
def sequences(C,same=SAME,diff=DIFF,wait=WAIT):
    T=[]
    for e,v in C.items():
        for i,b in enumerate(v):
            q=next((c for c in v[i+1:] if abs(c["d"]-b["d"])<diff),None)
            if q is None or abs(q["d"]-b["d"])>same: continue
            for a in v[i+1:]:
                if a["t"]>=q["t"]: break
                w1,w2=a["t"]-b["end"],q["t"]-a["end"]
                if min(abs(a["d"]-b["d"]),abs(a["d"]-q["d"]))>=diff and 0<=w1<=wait and 0<=w2<=wait: T.append(dict(rec=e,enc=e,b1=b,a=a,b2=q,w1=w1,w2=w2))
    return T
CACHE={}
def minute(name,pair):
    if name not in CACHE:
        p=AUDIO/(name+".wav")
        if not p.exists(): CACHE[name]=None
        else:
            y,rate=sf.read(p,always_2d=True,dtype="float32"); y=y[:,pair].T
            CACHE[name]=(rate,sosfiltfilt(butter(4,800,"highpass",fs=rate,output="sos"),y),sosfiltfilt(butter(4,(2000,24000),"bandpass",fs=rate,output="sos"),y))
    return CACHE[name]
def bands(w,rate):
    f=np.fft.rfftfreq(2*N,1/rate); P=np.abs(np.fft.rfft(w*np.hanning(w.shape[-1]),2*N))**2/w.shape[-1]; return np.array([P[...,(f>=a)&(f<b)].mean() for a,b in zip(E,E[1:])])
def measure(e,c,shift=0.):
    if (e,c["t"],shift) in CACHE: return CACHE[e,c["t"],shift]
    L=[];Q=[];pk=[]
    for t in c["x"]+shift:
        s=max((q for q in FILES[e] if q<=t),default=None); m=minute(FILES[e][s],PAIR[e]) if s is not None and t-s<60 else None
        if m is None: continue
        rate,hp,z=m; i=round((t-s)*rate); h=round(.005*rate); w0,w1=round(.001*rate),round(.002*rate)
        if i-h-round(.04*rate)<0 or i+h+w1>=hp.shape[1]: continue
        k=[i-h+int(np.argmax(np.abs(z[j,i-h:i+h]))) for j in (0,1)]; pk.append(20*np.log10(max(abs(z[0,k[0]]),1e-9)/(np.median(np.abs(z[0,i-round(.04*rate):i]))+1e-9)))
        L.append(np.mean([bands(hp[j,k[j]-w0:k[j]+w1],rate) for j in (0,1)],0)); Q.append(np.mean([bands(hp[j,k[j]-round(.03*rate)+n*(w0+w1):k[j]-round(.03*rate)+(n+1)*(w0+w1)],rate) for j in (0,1) for n in range(4)],0))
    r=None
    if len(L)>=2:
        L,Q=np.array(L),np.array(Q); q=np.median(Q,0); G=10*np.log10(np.maximum(L-q,.1*L)); G-=G.mean(1,keepdims=True); s=np.median(G,0); nz=10*np.log10(q)
        r=dict(c,s=s-s.mean(),noise=nz-nz.mean(),snr=float(10*np.log10(np.median(L.sum(1))/q.sum())),peak=float(np.median(pk)),n=len(L),half=(np.median(G[::2],0),np.median(G[1::2],0)))
    CACHE[e,c["t"],shift]=r; return r
def full(T,snr=SNR):
    U=[]
    for t in T:
        m=[measure(t["enc"],t[q]) for q in("b1","a","b2")]
        if all(x is not None and x["snr"]>=snr for x in m): U.append(dict(t,b1=m[0],a=m[1],b2=m[2]))
    n=Counter((t["rec"],t["b1"]["t"]) for t in U)
    for t in U: t["k"]=1/n[t["rec"],t["b1"]["t"]]
    return U
NEAR=table("near-join-calls.csv",lambda c:1,True); FAR=table("hawaii-codas.csv",lambda c:c["encounter"]=="2017-07-19" and float(c["likely"] or 0)>=.5)
def spread(T,f,k=0.,draws=1999,seed=3):
    r=np.random.default_rng(seed); return np.array([S["est"](*S["parts"](S["flipped"](T,r,k),f)) for _ in range(draws)])
def verdict(T,f):
    e=S["est"](*S["parts"](T,f)); z=spread(T,f); p=(1+(z>=e).sum())/(len(z)+1); days=sorted({t["rec"] for t in T}); one={d:float(S["est"](*S["parts"]([t for t in T if t["rec"]!=d],f))) for d in days}; hi=e+1.96*z.std()
    v="INCONCLUSIVE"
    if p<.025 and min(one.values())>0: v="MOVES TOWARD THE OTHER WHALE"
    elif hi<.2: v="A SHIFT OF .2 EXCLUDED"
    return e,e-1.96*z.std(),hi,p,one,v
def report(lab,T):
    print(lab+":",S["describe"](T))
    if len(T)<8: print("  too few"); return
    for n in ("spectrum","tilt","noise"):
        e,lo,hi,p,one,v=verdict(T,S["F"][n]); print(f"  {n:9s} {e:+.3f} [{lo:+.3f}, {hi:+.3f}] p {p:.3f}"+("  without each day "+" ".join(f"{d} {x:+.3f}" for d,x in one.items())+"  "+v if n=="spectrum" else ""))
if __name__=="__main__":
    f=S["F"]["spectrum"]
    if "--align" in sys.argv:
        for lab,C in (("near",NEAR),("far",FAR)):
            T=sequences(C); c={(t["enc"],t[q]["t"]):t[q] for t in T for q in("b1","a","b2")}
            for sh in (0,-.05,.05,-.2): v=[measure(e,q,sh) for (e,_),q in c.items()]; v=[q for q in v if q]; print(lab,"click times shifted",sh,"s: codas",len(v),"median SNR %.1f dB, peak over background %.1f dB"%(np.median([q["snr"] for q in v]),np.median([q["peak"] for q in v])))
            v=[measure(e,q) for (e,_),q in c.items()]; v=[q for q in v if q]; print("  odd/even clicks correlate",round(float(np.median([np.corrcoef(*q["half"])[0,1] for q in v])),3))
            for s in (3,6,10): U=full(T,s); print("  SNR >=",s,S["describe"](U))
            for sa,w in ((.3,30),(.5,15),(.5,30)): print("  same",sa,"wait",w,S["describe"](full(sequences(C,sa,1.,w))))
    elif "--power" not in sys.argv:
        report("NEAR (the score)",full(sequences(NEAR))); report("near, .5 ms and 30 s",full(sequences(NEAR,.5,1.,30.))); report("near, signal 3 dB",full(sequences(NEAR),3.)); report("near, signal 10 dB",full(sequences(NEAR),10.)); report("FAR, 19 July, groups kilometres apart",full(sequences(FAR)))
    else:
        for lab,T in (("near",full(sequences(NEAR))),("near, .5 ms, 30 s",full(sequences(NEAR,.5,1.,30.)))):
            r=np.random.default_rng(7)
            for k in (0,.1,.2,.3,.5):
                z=[S["est"](*S["parts"](S["flipped"](T,r,k),f)) for _ in range(400)]; print(lab,len(T),"planted",k,"estimate %.3f sd %.3f"%(np.mean(z),np.std(z)),"95th percentile at 0" if k==0 else "", round(float(np.percentile(z,97.5)),3) if k==0 else "found "+str(np.mean(np.array(z)>cut)))
                if k==0: cut=np.percentile(z,97.5)
