#!/usr/bin/env python3
"""Post-hoc S02 2 ms sensitivity split by printed ICI decimal precision."""
import argparse, csv, hashlib, math, random, statistics, sys
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

SHA="96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
TOL=Decimal("0.002")

def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=SHA: raise ValueError("pinned S02 SHA mismatch")
    groups={"<=3":defaultdict(list),">3":defaultdict(list)}; n=Counter(); dates=defaultdict(set); exact=Counter()
    with path.open(encoding="utf-8-sig",newline="") as f:
        for r in csv.DictReader(f):
            try:
                d=r["date"].strip(); y,m,day=map(int,d.split("-")); import datetime; dt=datetime.date(y,m,day)
                if dt.isoformat()!=d:continue
                c=r["clan_name"].strip(); t=r["coda_type"].strip(); kd=Decimal(r["nclicks"])
                if kd!=kd.to_integral_value():continue
                k=int(kd)
                if not 3<=k<=10 or not c or not t or c.lower() in {"na","#n/a"} or t.lower() in {"na","#n/a","noise","-noise"}: continue
                raw=[r[f"ICI{i}"].strip() for i in range(1,k)]; v=[Decimal(x) for x in raw]
                if any(not x.is_finite() or x<Decimal(".015") for x in v): continue
                digs=[]
                for x in raw:
                    mant=x.lower().split("e",1)[0]
                    digs.append(len(mant.partition(".")[2]))
                precision=max(digs); cls="<=3" if precision<=3 else ">3"; exact[precision]+=1
                b=int((sum(v)*100).quantize(Decimal("1"),rounding=ROUND_HALF_UP)); key=(c,t,k,b)
                groups[cls][key].append((d,v)); n[cls]+=1; dates[cls].add(d)
            except Exception: continue
    for cl in groups:
        groups[cl]={k:v for k,v in groups[cl].items() if len({d for d,_ in v})>=2 and max(Counter(d for d,_ in v).values())>=2}
    return groups,n,dates,exact

def pairs(rows):
    out=[]
    if rows:
        dim=max(range(len(rows[0][1])),key=lambda q:max(v[q] for _,v in rows)-min(v[q] for _,v in rows))
        ix=sorted(range(len(rows)),key=lambda i:(rows[i][1][dim],i))
        for pos,i in enumerate(ix):
            for z in range(pos+1,len(ix)):
                j=ix[z]
                if rows[j][1][dim]-rows[i][1][dim]>TOL: break
                if all(abs(a-b)<=TOL for a,b in zip(rows[i][1],rows[j][1])): out.append((i,j))
    return out

def run(path,reps,seed):
    groups,nrows,dates,exact=load(path)
    print("precision_digits "+" ".join(f"{k}={exact[k]}" for k in sorted(exact)))
    for cl in ("<=3",">3"):
        chunks=[]; obs=den=hits=0
        for key in sorted(groups[cl]):
            rows=groups[cl][key]; ct=Counter(d for d,_ in rows)
            pairs0=pairs(rows); d0=sum(v*(v-1)//2 for v in ct.values())
            den+=d0; hits+=sum(rows[i][0]==rows[j][0] for i,j in pairs0)
            chunks.append((rows,pairs0))
        obs=hits/den if den else math.nan
        rng=random.Random(seed); sims=[]
        fixed=den; active=[x for x in chunks if x[1]]
        for _ in range(reps):
            h=0
            for rows,edges in active:
                labs=[d for d,_ in rows]; rng.shuffle(labs)
                h+=sum(labs[i]==labs[j] for i,j in edges)
            sims.append(h/fixed if fixed else math.nan)
        p=(1+sum(x>=obs for x in sims))/(reps+1) if math.isfinite(obs) else math.nan
        ex=0.
        for rows,edges in chunks:
            ct=Counter(d for d,_ in rows); N=len(rows)
            ex+=len(edges)*sum(v*(v-1) for v in ct.values())/(N*(N-1))
        exact=ex/den if den else math.nan
        scored_dates={d for rows,_ in chunks for d,_ in rows}
        scored_rows=sum(len(rows) for rows,_ in chunks)
        print(f"precision class={cl} valid_rows={nrows[cl]} panel_rows={scored_rows} dates={len(scored_dates)} panels={len(groups[cl])} near_pairs={hits} eligible_pairs={den} rate={obs:.12g} null_mean={statistics.fmean(sims):.12g} exact_mean={ex/den if den else math.nan:.12g} null_min={min(sims):.12g} null_max={max(sims):.12g} p={p:.12g}")

def main():
    p=argparse.ArgumentParser();p.add_argument("input",type=Path);p.add_argument("--permutations",type=int,default=9999);p.add_argument("--seed",type=int,default=5601);a=p.parse_args()
    if a.permutations!=9999 or a.seed!=5601:p.error("frozen sensitivity uses 9,999 draws and seed 5601")
    try: run(a.input,a.permutations,a.seed)
    except (OSError,ValueError) as e: print(f"error: {e}",file=sys.stderr);return 2
    return 0
if __name__=="__main__":raise SystemExit(main())
