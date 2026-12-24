#!/usr/bin/env python3
"""Independent ridge calculation (Python scalar sums/pivoting) on same gated rows."""
import argparse
from pathlib import Path
import math
import collections
import statistics
import csv
import datetime
import numpy as np
import openpyxl
from score import records, evaluate

def alternate_eligible(coda,social):
    groups=collections.defaultdict(list)
    for row in csv.DictReader(coda.open(encoding="utf-8-sig")):
        if row["loc"]=="GAL" and row["date"] not in ("","#N/A","NA"):
            try: groups[datetime.date.fromisoformat(row["date"])].append(row)
            except ValueError: pass
    out=[]
    s=openpyxl.load_workbook(social,data_only=True)["Consolidated"]
    for date,area,size,cv,frac in list(s.values)[1:]:
        if area!=1 or date.date() not in groups: continue
        g=groups[date.date()]
        if len(set(r["grpvar"] for r in g))!=1 or len(set(r["clan_name"] for r in g))!=1: continue
        clan=g[0]["clan_name"]
        if clan in ("","NA","#N/A"): continue
        counts=collections.Counter()
        for row in g:
            if row["nclicks"].isdigit() and 3<=int(row["nclicks"])<=10:
                try: typ=float(row["coda_type"])
                except ValueError: continue
                if math.isfinite(typ): counts[typ]+=1
        n=sum(counts.values())
        if n<25 or not (size>0 and 0<=cv<.35 and 0<=frac<=1): continue
        # Direct unordered pair weighting, not squared counts formula.
        same=sum(math.comb(v,2) for v in counts.values())
        div=(math.comb(n,2)-same)/math.comb(n,2)
        out.append((date.year,clan,math.log(size),cv,math.log(n),div,frac))
    return sorted(out)

def solve(a,b):
    # Gaussian elimination with partial pivoting on normal equations.
    m=[list(x)+[y] for x,y in zip(a,b)]; n=len(b)
    for k in range(n):
        piv=max(range(k,n),key=lambda j:abs(m[j][k]))
        m[k],m[piv]=m[piv],m[k]
        factor=m[k][k]; m[k]=[v/factor for v in m[k]]
        for j in range(n):
            if k!=j:
                factor=m[j][k]
                m[j]=[v-factor*w for v,w in zip(m[j],m[k])]
    return [row[-1] for row in m]

def predict(train,test,clans,x,y,div,aug):
    feats=[list(v)+([d] if aug else []) for v,d in zip(x,div)]
    cols=list(zip(*feats))
    mean=[statistics.mean(c[i] for i in train) for c in cols]
    sd=[statistics.pstdev(c[i] for i in train) for c in cols]
    levels=sorted({clans[i] for i in train})
    f=[statistics.mean(clans[i]==c for i in train) for c in levels]
    design=[[1.]+[float(c==clans[i])-mu for c,mu in zip(levels,f)]+
            [(v-m)/s if s else 0. for v,m,s in zip(row,mean,sd)]
            for i,row in enumerate(feats)]
    n=len(design[0])
    a=[[math.fsum(design[i][j]*design[i][k] for i in train)+(4 if j==k and j>0 else 0)
        for k in range(n)] for j in range(n)]
    b=[math.fsum(design[i][j]*y[i] for i in train) for j in range(n)]
    beta=solve(a,b); coef=beta[-1] if aug else 0.
    if aug and coef<0:
        p,_=predict(train,test,clans,x,y,div,False)
        return p,coef
    return [min(1,max(0,math.fsum(a*b for a,b in zip(design[i],beta)))) for i in test],coef

def alternate(rows,div):
    years,clans,g,cv,n,_,y=zip(*rows)
    x=list(zip(g,cv,n)); res=[]
    for yr in sorted(set(years)):
        test=[i for i,v in enumerate(years) if v==yr]
        train=[i for i,v in enumerate(years) if v!=yr]
        b,_=predict(train,test,clans,x,y,div,False)
        a,c=predict(train,test,clans,x,y,div,True)
        res.append((yr,len(test),statistics.mean((p-y[i])**2 for i,p in zip(test,b)),
                   statistics.mean((p-y[i])**2 for i,p in zip(test,a)),c))
    return statistics.mean(r[2] for r in res),statistics.mean(r[3] for r in res),res

def main():
    p=argparse.ArgumentParser()
    p.add_argument("coda",type=Path);p.add_argument("social",type=Path);a=p.parse_args()
    e=records(a.coda,a.social); altrows=alternate_eligible(a.coda,a.social)
    assert len(e)==len(altrows)
    for x,z in zip(sorted(e),altrows):
        assert x[:2]==z[:2]
        assert max(abs(p-q) for p,q in zip(x[2:],z[2:]))<1e-12
    print("alternate selection and unordered-pair diversity match",len(e),"days")
    years=np.array([r[0] for r in e]); clans=np.array([r[1] for r in e]); x=np.array([r[2:5] for r in e])
    y=np.array([r[6] for r in e]);d=np.array([r[5] for r in e])
    b,a,rr=evaluate(years,clans,x,y,d); ab,aa,ar=alternate(e,d)
    dif=max(abs(v-w) for row,z in zip(rr,ar) for v,w in zip(row,z))
    print("largest difference in five year rows",f"{dif:.3g}")
    assert dif<1e-10
    blocks=[np.where((years==yr)&(clans==c))[0] for yr,c in sorted(set(zip(years,clans)))]
    rng=np.random.default_rng(1043);ge=0
    for _ in range(199):
        dp=d.copy()
        for idx in blocks: dp[idx]=rng.permutation(d[idx])
        nb,na,_=alternate(e,dp)
        ge+=nb-na>=ab-aa-1e-14
    print(f"scalar solver mean losses {ab:.8f} -> {aa:.8f}; null ge {ge}/199; plus-one p={(ge+1)/200:.3f}")

if __name__=="__main__":
    main()
