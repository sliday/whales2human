#!/usr/bin/env python3
"""Independent post-hoc S02 precision-stratum sensitivity recount."""
import argparse,csv,hashlib,math,random,statistics,sys
from collections import Counter,defaultdict
from decimal import Decimal,ROUND_HALF_UP
from pathlib import Path

PIN="96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
EPS=Decimal("0.002")

def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=PIN:raise RuntimeError("pinned S02 SHA mismatch")
    g={"<=3":defaultdict(list),">3":defaultdict(list)};nr=Counter();ds=defaultdict(set);exact=Counter()
    with path.open(encoding="utf-8-sig",newline="") as f:
        for row in csv.DictReader(f):
            try:
                rawdate=row["date"].strip(); yy,mm,dd=[int(z) for z in rawdate.split("-")]; import datetime; dateobj=datetime.date(yy,mm,dd)
                if dateobj.isoformat()!=rawdate:continue
                clan=row["clan_name"].strip(); form=row["coda_type"].strip(); kd=Decimal(row["nclicks"])
                if kd!=kd.to_integral_value() or kd<3 or kd>10:continue
                k=int(kd)
                if not clan or not form or clan.casefold() in ("na","#n/a") or form.casefold() in ("na","#n/a","noise","-noise"):continue
                strings=[row["ICI%d"%q].strip() for q in range(1,k)]; vec=tuple(Decimal(v) for v in strings)
                if any(not x.is_finite() or x<Decimal("0.015") for x in vec):continue
                precision=max(len(s.lower().split("e",1)[0].partition(".")[2]) for s in strings);exact[precision]+=1
                level="<=3" if precision<=3 else ">3"
                total=sum(vec,Decimal(0)); dbin=int((total/Decimal("0.01")).quantize(Decimal(1),rounding=ROUND_HALF_UP))
                g[level][(clan,form,k,dbin)].append((rawdate,vec));nr[level]+=1;ds[level].add(rawdate)
            except Exception:continue
    for level in g:
        g[level]={key:rows for key,rows in g[level].items() if len({d for d,_ in rows})>1 and max(Counter(d for d,_ in rows).values())>1}
    return g,nr,ds,exact

def links(rows):
    found=[]
    order=sorted(range(len(rows)),key=lambda i:(rows[i][1][0],i))
    for a,left in enumerate(order):
        for right in order[a+1:]:
            if rows[right][1][0]-rows[left][1][0]>EPS:break
            if all(abs(x-y)<=EPS for x,y in zip(rows[left][1],rows[right][1])):found.append((min(left,right),max(left,right)))
    return found

def report(path,draws,seed):
    groups,nrows,dates,exact=read(path)
    print("precision_digits "+" ".join(f"{k}={exact[k]}" for k in sorted(exact)))
    for level in ("<=3",">3"):
        data=[];good=possible=total=0
        for key in sorted(groups[level]):
            rows=groups[level][key]; pairs=links(rows); counts=Counter(x[0] for x in rows)
            possible+=sum(v*(v-1)//2 for v in counts.values());good+=sum(rows[i][0]==rows[j][0] for i,j in pairs);total+=len(pairs);data.append((rows,pairs))
        observed=good/possible if possible else math.nan;rng=random.Random(seed);sim=[]
        for _ in range(draws):
            successes=0
            for rows,pairs in data:
                if not pairs:continue
                labels=[x[0] for x in rows];rng.shuffle(labels)
                for i,j in pairs:
                    if labels[i]==labels[j]:successes+=1
            sim.append(successes/possible if possible else math.nan)
        expectation=0.
        for rows,pairs in data:
            c=Counter(x[0] for x in rows);n=len(rows)
            expectation+=len(pairs)*sum(v*(v-1) for v in c.values())/(n*(n-1))
        expectation=expectation/possible if possible else math.nan
        tail=sum(v>=observed for v in sim) if math.isfinite(observed) else 0
        p=(1+tail)/(draws+1) if math.isfinite(observed) else math.nan
        scored_dates={d for rows,_ in data for d,_ in rows};scored_rows=sum(len(rows) for rows,_ in data)
        print(f"precision class={level} valid_rows={nrows[level]} panel_rows={scored_rows} dates={len(scored_dates)} panels={len(groups[level])} near_pairs={good} eligible_pairs={possible} rate={observed:.12g} null_mean={statistics.fmean(sim):.12g} exact_mean={expectation:.12g} null_min={min(sim):.12g} null_max={max(sim):.12g} p={p:.12g}")

def main():
    ap=argparse.ArgumentParser();ap.add_argument("input",type=Path);ap.add_argument("--permutations",type=int,default=9999);ap.add_argument("--seed",type=int,default=5601);a=ap.parse_args()
    if a.permutations!=9999 or a.seed!=5601:ap.error("frozen sensitivity uses 9,999 draws and seed 5601")
    try:report(a.input,a.permutations,a.seed)
    except (OSError,RuntimeError,ValueError) as e:print(f"error: {e}",file=sys.stderr);return 2
    return 0
if __name__=="__main__":raise SystemExit(main())
