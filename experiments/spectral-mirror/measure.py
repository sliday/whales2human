"""python3 -I measure.py DATA OUT
DATA holds S04/*.xls,*.flac and Remote/*.xls,*.WAV. Inputs are checked against the published SHA-256.
Per-coda spectrum and pulse interval from audio. Bands: 24 log bands 1.5-12 kHz, 3 ms window (-1..+2 ms) round each click."""
import hashlib,pickle,sys,importlib.util
from pathlib import Path
import numpy as np, soundfile as sf, xlrd
from scipy.signal import butter,sosfiltfilt
HERE=Path(__file__).resolve().parent; DATA,OUT=map(Path,sys.argv[1:3])
sp=importlib.util.spec_from_file_location("rs",HERE.parent/"remote_shortage.py");rs=importlib.util.module_from_spec(sp);sp.loader.exec_module(rs)
PIN={}
for n in ("paired-opening","inputs","may-audio"):
    q=(HERE.parent/f"{n}.sha256").read_text().split(); PIN.update(zip(q[1::2],q[::2]))
def ok(p):
    k=f"{p.parent.name}/{p.name}"
    if hashlib.sha256(p.read_bytes()).hexdigest()!=PIN[k]: raise SystemExit("wrong version "+k)
    return p
E=np.geomspace(1500,12000,25); N=1024
def sheet(p,may):
    sh=xlrd.open_workbook(p).sheet_by_index(0); out=[]
    for i in range(1 if may else 0,sh.nrows):
        v=sh.row_values(i); t=[x for x in v[4 if may else 0:] if isinstance(x,float) and x>0]
        if len(t)<3 or min(np.diff(t))<=0: continue
        out.append((t,v[1] if may else None))
    out.sort(key=lambda q:q[0][0]); keep=[]
    for t,f in out:
        if any(len(t)==len(u) and max(abs(np.subtract(t,u)))<.005 for u,_ in keep[-6:]): continue
        keep.append((t,f))
    return keep
def bands(raw,rate,t0,win):
    f=np.fft.rfftfreq(N*2,1/rate); P=np.abs(np.fft.rfft(raw*np.hanning(len(raw)),N*2))**2/len(raw)
    return np.array([P[(f>=a)&(f<b)].mean() if ((f>=a)&(f<b)).any() else np.interp((a*b)**.5,f,P) for a,b in zip(E,E[1:])])
def codas(p,may):
    y,rate=sf.read(ok(p.with_suffix(".flac" if may else ".WAV")),always_2d=True); y=y.mean(1); z=rs.bandpass(y,rate); hp=sosfiltfilt(butter(4,800,"highpass",fs=rate,output="sos"),y); out=[]
    for t,foc in sheet(ok(p),may):
        c=rs.coda(z,rate,t); S=[];Q=[];lev=[];clip=[]
        for x in t:
            i=round(x*rate); a,b=i-round(.002*rate),i+round(.004*rate)
            if a-round(.05*rate)<0 or b+round(.01*rate)>=len(y): continue
            k=a+int(np.argmax(np.abs(z[a:b]))); w0,w1=round(.001*rate),round(.002*rate)
            S.append(bands(hp[k-w0:k+w1],rate,0,0)); lev.append(20*np.log10(abs(z[k])+1e-9)); clip.append((np.abs(y[k-w0:k+w1])>.99).sum()>=2)
            n0=k-round(.03*rate); Q.append(np.mean([bands(hp[n0+j*(w0+w1):n0+(j+1)*(w0+w1)],rate,0,0) for j in range(4)],0))
        if len(S)<3: continue
        S,Q=np.array(S),np.array(Q); q=np.median(Q,0); 
        L=10*np.log10(np.maximum(S-q,.1*S)); L-=L.mean(1,keepdims=True); s=np.median(L,0); s-=s.mean()
        nz=10*np.log10(q); nz-=nz.mean()
        out.append(dict(rec=p.stem,t=t[0],end=t[-1],n=len(t),g=np.diff(t),foc=foc,ipi=c["ipi"],rel=c["reliable"],s=s,half=(np.median(L[::2],0),np.median(L[1::2],0)),noise=nz,snr=float(10*np.log10(np.median(S.sum(1))/q.sum())),lev=float(np.median(lev)),clip=float(np.mean(clip))))
    return out
if __name__=="__main__":
    for name,may in (("S04",1),("Remote",0)):
        R={p.stem:codas(p,may) for p in sorted((DATA/name).glob("*.xls")) if p.with_suffix(".flac" if may else ".WAV").exists()}
        pickle.dump(R,open(OUT/f"{name}.pkl","wb")); A=[c for v in R.values() for c in v]
        print(name,"recordings",len(R),"codas",len(A),"reliable IPI",sum(c["rel"] for c in A),"median SNR",round(np.median([c["snr"] for c in A]),1),"clipped>0",round(np.mean([c["clip"]>0 for c in A]),3))
        r=[np.corrcoef(*[h-h.mean() for h in c["half"]])[0,1] for c in A]; print("  odd/even clicks of one coda, correlation of spectra: median",round(np.median(r),3))
