"""W02 conditional 20-minute return-survival forecast (exploratory)."""
from __future__ import annotations
import argparse, csv, hashlib, math
from pathlib import Path
import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter
from scipy.optimize import minimize

HERE=Path(__file__).resolve().parent
MANIFEST_SHA="12b3e74147c3ee497712ee967bd9b88346ae4936aa61e3519be10cac7efb1429"
DIALOGUE_SHA="1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
FLAGS={"sw061b":26830,"sw078a":35600,"sw085a":34260,"sw090b":32485,"sw106a":30655,"sw106b":32175,"sw114b":23390,"sw119a":33470,"sw119b":31620}
HORIZONS=(300.,600.,900.,1200.)

def digest(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1<<20),b""): h.update(b)
    return h.hexdigest()

def reconstruct(dialogues,tags):
    if digest(dialogues)!=DIALOGUE_SHA: raise ValueError("S01 dialogue SHA mismatch")
    manifest=HERE/"dive-events.csv"
    if digest(manifest)!=MANIFEST_SHA: raise ValueError("W02 event manifest SHA mismatch")
    with (HERE/"inputs.sha256").open(encoding="utf-8") as f:
        expected={line.strip().split("  ",1)[1]:line.strip().split("  ",1)[0] for line in f if "  " in line}
    with dialogues.open(encoding="utf-8-sig",newline="") as f: calls={i:r for i,r in enumerate(csv.DictReader(f),2)}
    with manifest.open(encoding="utf-8",newline="") as f: rows=list(csv.DictReader(f))
    depths={}
    tag_dates={r["tag"]:r["date"] for r in rows}
    for tag in sorted(tag_dates):
        year=tag_dates[tag][2:4]; path=tags/f"sw{year}_{tag[2:]}prh10.mat"; key=f"S06/{path.name}"
        if key not in expected or digest(path)!=expected[key]: raise ValueError(f"S06 hash mismatch/missing {key}")
        m=loadmat(path,squeeze_me=True,variable_names=["p","fs"]); fs=float(m["fs"]); raw=np.asarray(m["p"],float).copy()
        if fs!=10: raise ValueError(f"{tag}: expected 10 Hz")
        if tag in FLAGS: raw=raw[:round(fs*(FLAGS[tag]-30))]
        if raw.ndim!=1 or len(raw)<10 or not np.isfinite(raw).all(): raise ValueError(f"{tag}: invalid pressure")
        raw[0]=raw[1]; d=np.roll(median_filter(raw,5,mode="nearest"),2); d[:4]=np.nan
        depths[tag]=d
    out=[]
    for r in rows:
        row=int(r["dialogue_row"]); c=calls[row]; tag=r["tag"]; d=depths[tag]
        if c["Whale"]!="1" or not c["REC"].startswith(tag) or int(c["nClicks"])<5: raise ValueError(f"bad attribution/size row {row}")
        t=float(c["TsTo"]); gaps=[float(c[f"ICI{k}"]) for k in range(1,5)]; span=sum(gaps); t5=t+span; i5=math.floor(10*t5); i0=round(10*t)
        if i5+12050>len(d) or not np.isfinite(d[i5]): raise ValueError(f"insufficient horizon/depth row {row}")
        fast=int(span<.5); speed=(d[round(10*(t-1))]-d[round(10*(t-6))])/5
        # Latest completed 5 s shallow visit ending before click five.
        shallow=np.isfinite(d[:i5]) & (d[:i5]<=10); edges=np.diff(np.r_[False,shallow,False].astype(np.int8)); starts=np.flatnonzero(edges==1); ends=np.flatnonzero(edges==-1)-1
        qualified=[(a,b) for a,b in zip(starts,ends) if b-a+1>=50 and b<i5]
        left=int(not qualified)
        origin=0 if left else qualified[-1][1]+1
        elapsed=max(0.,(i5-origin)/10)
        near=(d[i5:i5+12050]<=10); startsret=np.flatnonzero(np.convolve(near.astype(np.int8),np.ones(50,dtype=np.int8),mode="valid")==50)
        valid=startsret[startsret<12000]
        event=bool(len(valid)); duration=float(valid[0]/10 if event else 1200.)
        # Match all three published W02 binary decisions exactly.
        measured=(fast,int(speed>=.9),int(not event))
        if measured!=tuple(int(r[k]) for k in ("fast","descending","away")): raise ValueError(f"W02 mismatch row {row}: {measured}")
        out.append(dict(date=r["date"],tag=tag,row=row,fast=fast,speed=float(speed),elapsed=float(elapsed),left=left,event=event,time=duration,depth=float(d[i5])))
    if len(out)!=45: raise ValueError(f"Expected 45 rows, found {len(out)}")
    return out

def design(train,test,full,include_depth=False):
    xt=np.array([[math.log1p(r["elapsed"]/60),r["left"],r["speed"]] for r in train],float)
    xv=np.array([[math.log1p(r["elapsed"]/60),r["left"],r["speed"]] for r in test],float)
    mu=xt[:,[0,2]].mean(axis=0); sd=xt[:,[0,2]].std(axis=0); sd[sd==0]=1
    xt[:,0]=(xt[:,0]-mu[0])/sd[0]; xt[:,2]=(xt[:,2]-mu[1])/sd[1]
    xv[:,0]=(xv[:,0]-mu[0])/sd[0]; xv[:,2]=(xv[:,2]-mu[1])/sd[1]
    if include_depth:
        train_depth = np.log([r["depth"] for r in train])
        test_depth = np.log([r["depth"] for r in test])
        mean_depth = train_depth.mean()
        sd_depth = train_depth.std() or 1.0
        xt = np.column_stack((xt, (train_depth - mean_depth) / sd_depth))
        xv = np.column_stack((xv, (test_depth - mean_depth) / sd_depth))
    if full:
        xt=np.column_stack([xt,[r["fast"] for r in train]])
        xv=np.column_stack([xv,[r["fast"] for r in test]])
    return np.column_stack([np.ones(len(xt)),xt]),np.column_stack([np.ones(len(xv)),xv])

def fit(train,full,include_depth=False):
    x,_=design(train,train,full,include_depth); t=np.array([r["time"] for r in train]); e=np.array([r["event"] for r in train],float)
    def objective(theta):
        beta=theta[:-1]; k=math.exp(theta[-1]); z=np.clip(k*(np.log(t)-x@beta),-745,700); H=np.exp(z)
        ll=e*(theta[-1]-x@beta+(k-1)*(np.log(t)-x@beta)-H)+(1-e)*(-H)
        return -float(ll.sum())+.125*float(beta[1:]@beta[1:])
    p=x.shape[1]; result=minimize(objective,np.r_[math.log(np.median(t)),np.zeros(p-1),0.],method="L-BFGS-B",bounds=[(-8,8)]*p+[(-3,3)])
    if not result.success and not np.isfinite(result.fun): raise RuntimeError(f"Weibull fit failed: {result.message}")
    return result.x

def pred(theta,x,h):
    z=math.exp(theta[-1])*(np.log(h)-x@theta[:-1]); return np.exp(-np.exp(np.clip(z,-745,700)))

def score(rows, include_depth=False):
    dates=sorted({r["date"] for r in rows}); per={d:{"b0":[],"b1":[],"delta":[]} for d in dates}; predictions=[]
    for held in dates:
        tr=[r for r in rows if r["date"]!=held]; te=[r for r in rows if r["date"]==held]
        _,x0=design(tr,te,False,include_depth); _,z0=design(tr,te,True,include_depth)
        b0=fit(tr,False,include_depth); b1=fit(tr,True,include_depth)
        y=np.array([[int(not r["event"] or r["time"]>=h) for h in HORIZONS] for r in te],float)
        p0=np.column_stack([pred(b0,x0,h) for h in HORIZONS]); p1=np.column_stack([pred(b1,z0,h) for h in HORIZONS])
        l0=(p0-y)**2; l1=(p1-y)**2; v0=float(l0.mean());v1=float(l1.mean())
        per[held]={"b0":v0,"b1":v1,"delta":v0-v1,"horizon_b0":l0.mean(0),"horizon_b1":l1.mean(0)}
        for j,r in enumerate(te): predictions.append((held,r,p0[j].tolist(),p1[j].tolist(),y[j].tolist()))
    b0=float(np.mean([per[d]["b0"] for d in dates])); b1=float(np.mean([per[d]["b1"] for d in dates])); delta=b0-b1
    loo=[float(np.mean([per[d]["delta"] for d in dates if d!=omit])) for omit in dates]
    return dates,per,b0,b1,delta,loo,predictions

def print_diagnostics(dates, per, delta, loo, predictions):
    horizon_b0 = np.mean([per[date]["horizon_b0"] for date in dates], axis=0)
    horizon_b1 = np.mean([per[date]["horizon_b1"] for date in dates], axis=0)
    print("horizon_min,Brier_B0,Brier_B1,delta,returns,misses_B0,misses_B1")
    for i, horizon in enumerate(HORIZONS):
        events = [(p0[i], p1[i]) for _, _, p0, p1, y in predictions if y[i] == 0]
        print(f"{horizon/60:.0f},{horizon_b0[i]:.9f},{horizon_b1[i]:.9f},"
              f"{horizon_b0[i]-horizon_b1[i]:+.9f},{len(events)},"
              f"{sum(p0 >= .5 for p0, _ in events)},{sum(p1 >= .5 for _, p1 in events)}")
    print("event_miss_date,row,horizon_min,B0_survival,B1_survival,miss_B0,miss_B1")
    for date, row, baseline, tempo, target in predictions:
        for h, p0, p1, y in zip(HORIZONS, baseline, tempo, target):
            if y == 0 and (p0 >= .5 or p1 >= .5):
                print(f"{date},{row['row']},{h/60:.0f},{p0:.9f},{p1:.9f},"
                      f"{int(p0 >= .5)},{int(p1 >= .5)}")
    print("omitted_date,evaluation_rows,delta_without_date,change_in_delta")
    for date, value in zip(dates, loo):
        print(f"{date},{sum(d != date for d, *_ in predictions)},{value:+.9f},{value-delta:+.9f}")
    largest_influence = max(zip(dates, loo), key=lambda item: abs(item[1] - delta))
    date, value = largest_influence
    print(f"largest_date_influence={date} delta_without={value:+.9f} change={value-delta:+.9f}")


def print_depth_sensitivity(rows):
    if any(not np.isfinite(row["depth"]) or row["depth"] <= 0 for row in rows):
        raise ValueError("The log-depth sensitivity requires positive finite depth at click five")
    dates, per, b0, b1, delta, loo, _ = score(rows, include_depth=True)
    print(f"post_score_log_depth_IBS_B0={b0:.9f} IBS_B1={b1:.9f} delta={delta:+.9f}")
    print("log_depth_date,IBS_B0,IBS_B1,delta,delta_without_date")
    for date, without in zip(dates, loo):
        result = per[date]
        print(f"{date},{result['b0']:.9f},{result['b1']:.9f},{result['delta']:+.9f},{without:+.9f}")


def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--dialogues",type=Path,required=True); ap.add_argument("--tags",type=Path,required=True); a=ap.parse_args()
    rows=reconstruct(a.dialogues,a.tags); dates,per,b0,b1,delta,loo,preds=score(rows)
    print(f"n={len(rows)} events={sum(r['event'] for r in rows)} censored={sum(not r['event'] for r in rows)} left_phase={sum(r['left'] for r in rows)} dates={len(dates)}")
    print("date,n,event,censored,left_phase,IBS_B0,IBS_B1,delta")
    for d in dates:
        q=[r for r in rows if r['date']==d]; x=per[d]; print(f"{d},{len(q)},{sum(r['event'] for r in q)},{sum(not r['event'] for r in q)},{sum(r['left'] for r in q)},{x['b0']:.9f},{x['b1']:.9f},{x['delta']:+.9f}")
    print(f"equal_date_IBS_B0={b0:.9f} IBS_B1={b1:.9f} delta={delta:+.9f} min_leave_one_date_out={min(loo):+.9f} max_leave_one_date_out={max(loo):+.9f} positive_dates={sum(per[d]['delta']>0 for d in dates)}/7")
    print("date,row,fast,speed,elapsed_s,left_censored,event,time_s,B0_S300,S600,S900,S1200,B1_S300,S600,S900,S1200,Y300,Y600,Y900,Y1200")
    for d, r, p0, p1, y in preds:
        print(f"{d},{r['row']},{r['fast']},{r['speed']:.6f},{r['elapsed']:.1f},"
              f"{r['left']},{int(r['event'])},{r['time']:.1f},"
              + ",".join(f"{p:.6f}" for p in p0 + p1) + "," + ",".join(str(int(value)) for value in y))
    # Caller-credit sensitivity; model unchanged except these two rows removed.
    slim=[r for r in rows if r['row'] not in {2100,2152}]; dates2,per2,c0,c1,cd,loo2,_=score(slim)
    print(f"without_rows_2100_2152 n={len(slim)} IBS_B0={c0:.9f} IBS_B1={c1:.9f} delta={cd:+.9f} min_LOO={min(loo2):+.9f} max_LOO={max(loo2):+.9f}")
    print_diagnostics(dates,per,delta,loo,preds)
    print_depth_sensitivity(rows)


if __name__=="__main__": main()
