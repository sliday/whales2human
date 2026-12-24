"""Exploratory comparison of annotated S07 clicks with matched unlabeled peaks."""
import argparse, csv, hashlib, math, sys, wave
from collections import defaultdict
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

import numpy as np
from scipy.signal import butter, find_peaks, sosfiltfilt

FS = 120000
CLIPS = [i for i in range(1204, 1423) if i != 1390]
MANIFEST = Path(__file__).with_name("stereo-caller-label.sha256")

def num(s):
    try: return float(s)
    except (TypeError, ValueError): return 0.0

def verify(root):
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        h, rel = line.split(maxsplit=1); p = root / rel
        if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest() != h:
            raise ValueError(f"input hash mismatch: {rel}")

def rows(path):
    out=[]
    with path.open(encoding="utf-8-sig", newline="") as f:
        for line,r in enumerate(csv.DictReader(f),2):
            if line not in range(2,220) or r.get("Tag") != "sw061b": continue
            n=int(num(r.get("nClicks")))
            gaps=[]
            for k in range(1,41):
                if len(gaps)>=n-1: break
                g=num(r.get(f"ICI{k}"))
                if g<=0: break
                gaps.append(g)
            if n<1: continue
            t=[num(r["TsTo"])]
            for g in gaps: t.append(t[-1]+g)
            out.append(dict(line=line,rec=r["REC"],whale=int(num(r["Whale"])),t=t,dur=num(r["Duration"])))
    recs=[]
    for r in sorted(out,key=lambda z:z["line"]):
        if r["rec"] not in recs: recs.append(r["rec"])
    ordered=[]
    for rec in recs: ordered += sorted((r for r in out if r["rec"]==rec),key=lambda z:(z["whale"],z["line"]))
    if len(ordered)!=218: raise ValueError(f"expected 218 mapped rows, got {len(ordered)}")
    return list(zip(CLIPS,ordered))

def readwav(path):
    with wave.open(str(path),"rb") as w:
        if (w.getnchannels(),w.getframerate(),w.getsampwidth())!=(2,FS,2): raise ValueError("bad WAV format")
        return np.frombuffer(w.readframes(w.getnframes()),dtype="<i2").reshape(-1,2).copy()

def corr(a,b):
    n=len(a); h=np.hanning(n); a=(a-a.mean())*h; b=(b-b.mean())*h
    L=2*n; N=32
    cc=np.fft.irfft(np.conj(np.fft.rfft(a,L))*np.fft.rfft(b,L),L*N)*N
    cc=np.r_[cc[-n*N:],cc[:n*N+1]]
    lags=np.arange(-n*N,n*N+1)/N/FS*1e6
    use=np.abs(lags)<=40.0
    denom=math.sqrt(float(a@a)*float(b@b))
    return float(np.max(np.abs(cc[use]))/denom) if denom else 0.0

def groups(root):
    # Reuse the established exact-PCM overlap search, restricted to mapped files.
    import importlib.util
    spec=importlib.util.spec_from_file_location("waveforms",Path(__file__).with_name("waveforms.py"))
    mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    files={i:root/"S07"/f"{i}.wav" for i in CLIPS}
    buf=StringIO()
    with redirect_stdout(buf): mod.overlap(files,False,groups_only=True)
    out={}
    for line in buf.getvalue().splitlines()[1:]:
        name,g=line.split(","); out[int(name[:-4])]=int(g)
    if len(out)!=218: raise ValueError("overlap grouping incomplete")
    return out

def score(root):
    verify(root); joined=rows(root/"S19A"/"dswp-2014-2016-retagged-maor-2025.csv"); comps=groups(root)
    sos=butter(4,[2000,45000],fs=FS,btype="bandpass",output="sos")
    records=[]; counts=defaultdict(int)
    for clip,r in joined:
        raw=readwav(root/"S07"/f"{clip}.wav")
        if abs(len(raw)/FS-1-r["dur"])>2/FS: raise ValueError(f"duration mismatch at {clip}")
        y=sosfiltfilt(sos,raw.astype(float),axis=0)
        amp=np.abs(y[:,0])+np.abs(y[:,1])
        magnitude=np.abs(raw.astype(np.int32))
        marks=[]
        for t in r["t"]:
            counts["marked"]+=1; k=round((t-r["t"][0]+.5)*FS)
            if any(abs(t-u)<=.003 for rr in joined if rr[0]==clip and rr[1]["line"]!=r["line"] for u in rr[1]["t"]): counts["ambiguous"]+=1; continue
            lo=max(0,k-240); hi=min(len(y),k+241); j=lo+int(np.argmax(amp[lo:hi]))
            if j<60 or j+60>len(y): counts["edge"]+=1; continue
            if np.max(magnitude[j-60:j+61])>=.999*32767: counts["clipped"]+=1; continue
            marks.append((j,float(amp[j]),corr(y[j-60:j+60,0],y[j-60:j+60,1]),t))
        peaks,_=find_peaks(amp,distance=240)
        dec=[]
        for j in peaks:
            if j<60 or j+60>len(y) or np.max(magnitude[j-60:j+61])>=.999*32767: continue
            if any(abs(j-round((u-r["t"][0]+.5)*FS))<360 for rr in joined for u in rr[1]["t"] if rr[0]==clip): continue
            dec.append((int(j),float(amp[j]),corr(y[j-60:j+60,0],y[j-60:j+60,1])))
        counts["decoy_candidates"]+=len(dec)
        used=set()
        for j,a,c,t in sorted(marks,key=lambda z:z[3]):
            opts=[(abs(20*math.log10(d[1]/a)),abs(d[0]-j),d[0],ix,d) for ix,d in enumerate(dec) if ix not in used and d[1]>0 and abs(20*math.log10(d[1]/a))<=3]
            if not opts: counts["unmatched_mark"]+=1; continue
            _,_,_,ix,d=min(opts); used.add(ix); counts["paired"]+=1
            records.append((clip,comps[clip],j,c,d[0],d[2],c-d[2]))
        counts["unmatched_decoy"] += max(0,len(dec)-len(used))
    by=defaultdict(list)
    for row in records: by[row[1]].append(row[-1])
    cs={g:float(np.median(v)) for g,v in by.items()}
    pos=sum(x>0 for x in cs.values()); neg=sum(x<=0 for x in cs.values()); n=len(cs)
    p=sum(math.comb(n,k) for k in range(pos,n+1))/2**n if n else 1.0
    return records,cs,counts,p

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("root",type=Path); ap.add_argument("--details",action="store_true"); a=ap.parse_args()
    records,cs,counts,p=score(a.root)
    print("metric,marked_minus_decoy_ncc")
    print(f"summary,{len(records)},{len(cs)},{np.median(list(cs.values())) if cs else 0:.12g},{sum(x>0 for x in cs.values())},{sum(x<=0 for x in cs.values())},{p:.12g}")
    for k in ("marked","ambiguous","edge","clipped","decoy_candidates","paired","unmatched_mark","unmatched_decoy"):
        print("count",k,counts[k])
    print("component,median_delta")
    for g,v in sorted(cs.items()): print(g,f"{v:.12g}")
    if a.details:
        print("clip,component,mark_sample,mark_ncc,decoy_sample,decoy_ncc,delta")
        for row in records: print(*row,sep=",")
if __name__=="__main__": main()
