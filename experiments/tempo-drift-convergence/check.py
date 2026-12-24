#!/usr/bin/env python3
"""Independent Decimal recount of the frozen S01 paired-stream analysis."""
import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec=40
PIN="1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DATES={"sw106a":"2014-04-16","sw106b":"2014-04-16","sw114a":"2014-04-24","sw114b":"2014-04-24","sw119a":"2014-04-29","sw119b":"2014-04-29","sw061b":"2015-03-02","sw078a":"2015-03-19","sw078b":"2015-03-19","sw078c":"2015-03-19","sw085a":"2015-03-26","sw090a":"2015-03-31","sw090b":"2015-03-31","sw091a":"2015-04-01","sw091b":"2015-04-01","sw097a":"2015-04-07","sw100a":"2015-04-10","sw100b":"2015-04-10","sw115b":"2016-04-24","sw133a":"2016-05-12","sw133b":"2016-05-12","sw134a":"2016-05-13"}
BAN={"sw061b002_14375","sw085a001_1109","sw085a002_9376"}
CANON={"2015-03-02":"sw061b","2015-03-19":"sw078a","2015-03-26":"sw085a","2015-03-31":"sw090a","2015-04-01":"sw091a","2015-04-07":"sw097a","2015-04-10":"sw100a","2014-04-24":"sw114b","2014-04-29":"sw119a","2016-05-12":"sw133a"}

def dec(x): return Decimal(str(x))
def median(a):
    a=sorted(a); n=len(a)
    if n%2:return a[n//2]
    return (a[n//2-1]+a[n//2])/2
def load(path):
    raw=Path(path).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==PIN
    rows=list(csv.DictReader(raw.decode("utf-8-sig").splitlines()))
    for i,r in enumerate(rows,2):
        r["line"]=i; r["t"]=dec(r["TsTo"]); r["date"]=DATES[r["REC"][:6]]
    return rows
def build(rows,canonical):
    g=defaultdict(lambda:defaultdict(list))
    for r in rows:
        if r["REC"] in BAN or r["Whale"] not in ("1","2"):continue
        if canonical and r["REC"][:6]!=CANON.get(r["date"]):continue
        g[(r["date"],r["REC"],int(r["nClicks"]))][r["Whale"]].append(r)
    runs=[]
    for (date,rec,n),role in sorted(g.items()):
        seq=[]
        for label in ("1","2"):
            z=sorted(role[label],key=lambda r:r["t"]); counts=Counter(r["t"] for r in z)
            seq.append([r for r in z if counts[r["t"]]==1])
        good=[]
        def emit():
            nonlocal good
            if len(good)>=3:runs.append((date,rec,n,good))
            good=[]
        for a,b in zip(*seq):
            if a["t"]==b["t"] or abs(a["t"]-b["t"])>Decimal("8"):emit();continue
            vals=[]
            for r in (a,b):
                q=[dec(r[f"ICI{j}"]) for j in range(1,n) if dec(r[f"ICI{j}"])>0]
                vals.append(median(q).ln() if len(q)>=3 else None)
            if None in vals:emit();continue
            x1,x2=vals;good.append((a,b,x1,x2,(x1+x2)/2,x2-x1))
        emit()
    return runs
def trans(runs):
    out=[]
    for ix,(date,rec,n,pairs) in enumerate(runs):
        for k,(a,b) in enumerate(zip(pairs,pairs[1:])):
            out.append({"date":date,"rec":rec,"n":n,"run":ix,"d0":a[5],"d1":b[5],"u0":abs(a[5]),"u1":abs(b[5]),"lines":[a[0]["line"],a[1]["line"],b[0]["line"],b[1]["line"]]})
    return out
def model(dat,x,y):
    groups=defaultdict(list)
    for r in dat:groups[(r["date"],r["rec"],r["n"])].append(r)
    nd=len({r["date"] for r in dat}); nr=Counter(k[0] for k in groups)
    xx=[];yy=[];ww=[]
    for key,z in groups.items():
        w=Decimal(1)/(nd*nr[key[0]]*len(z))
        for r in z:xx.append(r[x]);yy.append(r[y]);ww.append(w)
    sw=sum(ww); mx=sum(a*b for a,b in zip(xx,ww))/sw;my=sum(a*b for a,b in zip(yy,ww))/sw
    den=sum(w*(x0-mx)**2 for x0,w in zip(xx,ww))
    b=sum(w*(x0-mx)*(y0-my) for x0,y0,w in zip(xx,yy,ww))/den if den else Decimal(0)
    return my-b*mx,b
def verify(inp,outp,canonical):
    rows=load(inp);runs=build(rows,canonical);tt=trans(runs);dates=sorted({r["date"] for r in tt})
    assert len(runs)==(29 if canonical else 37),(len(runs),canonical)
    assert len(tt)==(187 if canonical else 217),(len(tt),canonical)
    vals=defaultdict(list); ledger={}
    for date in dates:
        train=[r for r in tt if r["date"]!=date];a,b=model(train,"d0","d1");c,e=model(train,"u0","u1")
        by=defaultdict(list)
        for r in tt:
            if r["date"]==date:
                q=abs(a+b*r["d0"])-r["u1"];qa=c+e*r["u0"]-r["u1"]
                by[(r["rec"],r["n"])].append((q,qa))
                ledger[(r["date"],r["rec"],r["n"],r["lines"][0],r["lines"][1],r["lines"][2],r["lines"][3])]=(q,qa)
        vals[date]={k:sum(sum(pair[j] for pair in z)/len(z) for z in by.values())/len(by) for j,k in ((0,"q"),(1,"q_abs"))}
    shifts=defaultdict(list)
    for date,rec,n,pairs in runs:
        actual=sum(abs(p[5]) for p in pairs)/len(pairs)
        run_offsets=[]
        for off in range(1,len(pairs)):
            shifted=sum(abs(pairs[(i+off)%len(pairs)][3]-pairs[i][2]) for i in range(len(pairs)))/len(pairs)
            run_offsets.append(shifted-actual)
        shifts[date].append(sum(run_offsets)/len(run_offsets))
    shift_date={d:sum(z)/len(z) for d,z in shifts.items()}
    out=json.loads(Path(outp).read_text(encoding="utf-8"))
    assert out["canonical_sensitivity"]==canonical
    assert out["n_runs"]==len(runs) and out["n_pairs"]==sum(len(r[3]) for r in runs) and out["n_transitions"]==len(tt)
    assert out["dates"]==dates
    for date in dates:
        for key in ("q","q_abs"):
            assert abs(out["date_scores"][date][key]-float(vals[date][key]))<1e-10,(date,key)
    assert len(ledger)==len(out["transition_ledger"])
    for r in out["transition_ledger"]:
        k=(r["date"],r["rec"],r["nclicks"],r["line10"],r["line20"],r["line11"],r["line21"])
        assert k in ledger
        assert abs(r["q"]-float(ledger[k][0]))<1e-10 and abs(r["q_abs"]-float(ledger[k][1]))<1e-10
    mean=sum(v["q_abs"] for v in vals.values())/len(vals)
    assert abs(out["mean_q_abs"]-float(mean))<1e-10
    assert set(out["circular_shift_by_date"])==set(shift_date)
    for date,v in shift_date.items():
        assert abs(out["circular_shift_by_date"][date]-float(v))<1e-10,("shift",date)
    assert abs(out["circular_shift_mean"]-float(sum(shift_date.values())/len(shift_date)))<1e-10
    print(f"PASS canonical={canonical} dates={len(dates)} runs={len(runs)} pairs={sum(len(r[3]) for r in runs)} transitions={len(tt)} date_Qabs={float(mean):.12f}")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("input");p.add_argument("output");p.add_argument("--canonical",action="store_true");a=p.parse_args();verify(a.input,a.output,a.canonical)
