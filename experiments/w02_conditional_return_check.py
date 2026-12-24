"""Independent direct checker for W02 conditional return survival."""
import argparse,csv,hashlib,math
from pathlib import Path
import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter
from scipy.optimize import minimize

HERE=Path(__file__).resolve().parent
MANIFEST="12b3e74147c3ee497712ee967bd9b88346ae4936aa61e3519be10cac7efb1429"
DIALOGUE="1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
FLAGS={"sw061b":26830,"sw078a":35600,"sw085a":34260,"sw090b":32485,"sw106a":30655,"sw106b":32175,"sw114b":23390,"sw119a":33470,"sw119b":31620}
H=np.array([300.,600.,900.,1200.])
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def source_rows(dialogues,tags):
    if sha(dialogues)!=DIALOGUE or sha(HERE/"dive-events.csv")!=MANIFEST: raise AssertionError("input hash mismatch")
    index={}
    for ln in (HERE/"inputs.sha256").read_text(encoding="utf8").splitlines():
        bits=ln.split("  ");
        if len(bits)==2:index[bits[1]]=bits[0]
    with dialogues.open(encoding="utf-8-sig",newline="") as f: calls={n:r for n,r in enumerate(csv.DictReader(f),2)}
    with (HERE/"dive-events.csv").open(encoding="utf8",newline="") as f: m=list(csv.DictReader(f))
    raw={}; dates={a["tag"]:a["date"] for a in m}
    for tag in dates:
        fn=f"sw{dates[tag][2:4]}_{tag[2:]}prh10.mat"; path=tags/fn
        if sha(path)!=index["S06/"+fn]: raise AssertionError("tag SHA mismatch "+fn)
        x=loadmat(path,squeeze_me=True,variable_names=["p","fs"]); p=np.asarray(x["p"],dtype=np.float64).reshape(-1)
        if float(x["fs"])!=10:raise AssertionError("fs")
        if tag in FLAGS:p=p[:10*(FLAGS[tag]-30)]
        p[0]=p[1]; z=np.roll(median_filter(p,size=5,mode="nearest"),2); z[:4]=np.nan; raw[tag]=z
    ans=[]
    for a in m:
        n=int(a["dialogue_row"]); c=calls[n]; z=raw[a["tag"]]; t=float(c["TsTo"]); gaps=sum(float(c[f"ICI{k}"]) for k in range(1,5)); t5=t+gaps; j=int(math.floor(t5*10)); first=int(round((t-6)*10)); last=int(round((t-1)*10))
        if j+12050>len(z):raise AssertionError("coverage")
        v=z[j:j+12050]<=10; starts=np.flatnonzero(np.convolve(v.astype(int),np.ones(50,dtype=int),"valid")==50); starts=starts[starts<12000]
        shallow=z[:j]<=10; padded=np.r_[False,shallow,False].astype(int); edges=np.diff(padded); ends=np.flatnonzero(edges==-1)-1; shallow_starts=np.flatnonzero(edges==1)
        prev=[(s,e) for s,e in zip(shallow_starts,ends) if e-s+1>=50 and e<j]
        cens=int(len(prev)==0); beginning=0 if cens else prev[-1][1]+1; elapsed=max(0.,(j-beginning)/10)
        speed=(z[last]-z[first])/5.; event=bool(len(starts)); dur=float(starts[0]/10 if event else 1200.)
        if (int(gaps<.5),int(speed>=.9),int(not event))!=tuple(int(a[k]) for k in ("fast","descending","away")):raise AssertionError(f"published decision mismatch {n}")
        ans.append((a["date"],int(a["dialogue_row"]),int(gaps<.5),speed,elapsed,cens,event,dur))
    return ans

def fit_predict(train,test,include_tempo):
    raw=np.array([[np.log1p(r[4]/60),r[5],r[3]] for r in train]); val=np.array([[np.log1p(r[4]/60),r[5],r[3]] for r in test]); mean=raw[:,[0,2]].mean(0); sd=raw[:,[0,2]].std(0);sd[sd==0]=1
    raw[:,0]=(raw[:,0]-mean[0])/sd[0];raw[:,2]=(raw[:,2]-mean[1])/sd[1];val[:,0]=(val[:,0]-mean[0])/sd[0];val[:,2]=(val[:,2]-mean[1])/sd[1]
    if include_tempo:raw=np.column_stack((raw,[r[2] for r in train]));val=np.column_stack((val,[r[2] for r in test]))
    A=np.column_stack((np.ones(len(raw)),raw));B=np.column_stack((np.ones(len(val)),val));times=np.array([r[7] for r in train]);event=np.array([r[6] for r in train],float)
    def nll(q):
        b=q[:-1];k=np.exp(q[-1]);u=k*(np.log(times)-A@b);risk=np.exp(np.clip(u,-745,700));ll=event*(q[-1]-k*(A@b)+(k-1)*np.log(times)-risk)+(1-event)*(-risk);return -ll.sum()+.125*np.sum(b[1:]**2)
    q0=np.r_[np.log(np.median(times)),np.zeros(A.shape[1]-1),0.]
    opt=minimize(nll,q0,method="L-BFGS-B",bounds=[(-8,8)]*(A.shape[1])+[(-3,3)])
    if not np.isfinite(opt.fun):raise AssertionError("nonfinite fit")
    surv=[]
    for h in H:
        risk=np.exp(np.clip(np.exp(opt.x[-1])*(np.log(h)-B@opt.x[:-1]),-745,700));surv.append(np.exp(-risk))
    return np.array(surv).T

def calculate(r):
    dates=sorted({x[0] for x in r}); table={}
    for d in dates:
        tr=[x for x in r if x[0]!=d];te=[x for x in r if x[0]==d]
        y=np.array([[int(not x[6] or x[7]>=h) for h in H] for x in te],float)
        s0=fit_predict(tr,te,False);s1=fit_predict(tr,te,True);table[d]=(float(np.mean((s0-y)**2)),float(np.mean((s1-y)**2)))
    d0=np.mean([v[0]-v[1] for v in table.values()]);return table,float(np.mean([x[0] for x in table.values()])),float(np.mean([x[1] for x in table.values()])),float(d0)

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--dialogues",type=Path,required=True);ap.add_argument("--tags",type=Path,required=True);a=ap.parse_args();r=source_rows(a.dialogues,a.tags);t,b0,b1,delta=calculate(r)
    print(f"independent n={len(r)} events={sum(x[6] for x in r)} censored={sum(not x[6] for x in r)} left_phase={sum(x[5] for x in r)}")
    print(f"B0={b0:.9f} B1={b1:.9f} delta={delta:+.9f}")
    for d,(x,y) in t.items():print(f"{d} {x:.9f} {y:.9f} {x-y:+.9f}")
if __name__=="__main__":main()
