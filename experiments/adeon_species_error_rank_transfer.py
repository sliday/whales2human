"""T-2070. Compare literal ADEON worksheet flags on frozen development hours."""
import argparse, csv, datetime as dt, hashlib, json, math, random
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path

SPECIES = ("SpermWhale", "PorpoiseKogia", "DolphinClick", "DolphinWhistle")
FILES = {
    "ADEON3_2018-11_BLE.csv": "ee4af8fe2342b33f6733c93ab237b010f13b383f0c2536c98e1be0f8406bf047",
    "ADEON3_2018-11_SAV.csv": "2438cd0d5dc01a4fbdef7e58c6b16d791b74154054eba10f66af5e5477525960",
    "ADEON4_2019-10_BLE.csv": "11893f45ba8ba0ec2cb4c26a64c42cb54bdd54c6e99dca7479f9af1765f86a6b",
    "ADEON4_2019-10_SAV.csv": "716fd2f324ddbe43481a3026cd37177801e7cda9cace84f4db3664a7148b544b",
}
DATE_SHA = "ccdeff6202496391d4bf63a02b21dca0a54322ca935405f9e9f64faebf9cbeb6"
SEED, DRAWS = 20261223, 10000

def digest(path):
    h=hashlib.sha256()
    with open(path,"rb") as f:
        for b in iter(lambda:f.read(1<<20),b""): h.update(b)
    return h.hexdigest()

def date_time(s):
    s=s.strip().replace("Z","+00:00")
    try: return dt.datetime.fromisoformat(s)
    except ValueError: return dt.datetime.strptime(s,"%Y-%m-%d %H:%M")

def ranks(xs):
    order=sorted(range(len(xs)),key=lambda i:xs[i]); out=[0.0]*len(xs); i=0
    while i<len(order):
        j=i+1
        while j<len(order) and xs[order[j]]==xs[order[i]]: j+=1
        r=((i+1)+j)/2
        for k in order[i:j]: out[k]=r
        i=j
    return out

def corr(a,b):
    x,y=ranks(a),ranks(b)
    n=len(x)
    if n>1 and len(set(x))==len(set(y))==n:
        # With no ties, keep both parts integral until the final division.
        # For one adjacent swap out of four this gives 48/60, exactly the
        # same float as the inclusive 0.80 cutoff.
        denominator=n*(n*n-1)
        squared=sum((int(u)-int(v))**2 for u,v in zip(x,y))
        return (denominator-6*squared)/denominator
    # Ties require the correlation of average ranks.
    mx=sum(x)/len(x); my=sum(y)/len(y)
    xx=sum((v-mx)**2 for v in x); yy=sum((v-my)**2 for v in y)
    if xx==0 or yy==0: return None
    return sum((u-mx)*(v-my) for u,v in zip(x,y))/math.sqrt(xx*yy)

def quantile(xs,q):
    if not xs: return None
    xs=sorted(xs); pos=(len(xs)-1)*q; lo=int(pos); hi=min(lo+1,len(xs)-1)
    return xs[lo]+(xs[hi]-xs[lo])*(pos-lo)

def review_diagnostics(raw, overlap_keys, primary):
    """After-scoring controls, kept separate from the frozen comparison."""
    deployments = ("ADEON3", "ADEON4")
    removed = defaultdict(Counter)
    for site, hour, deployment, _, _ in raw:
        if (site, hour) in overlap_keys:
            removed[site, hour][deployment] += 1
    if any(site != "BLE" or counts != {d: 1 for d in deployments}
           for (site, _), counts in removed.items()):
        raise SystemExit("unexpected excluded overlap provenance")
    automated_counts, included_counts = {}, {}
    for dep in deployments:
        automated_counts[dep] = [primary[dep][sp]["validated0_auto1"] + primary[dep][sp]["validated1_auto1"]
                                 for sp in SPECIES]
        included_counts[dep] = [sum(fields[sp] in (("0", "1"), ("1", "0"))
                                    for site, _, deployment, _, fields in raw
                                    if site == "BLE" and deployment == dep)
                                for sp in SPECIES]
    pairs = list(permutations(range(4)))
    keys = [hour for _, hour in removed]
    total = sum(v["unequal_flags"] for dep in primary.values() for v in dep.values())
    unmarked = sum(v["validated0_auto1"] for dep in primary.values() for v in dep.values())
    return {
        "ble_unequal_flags": total,
        "ble_automated_positive_without_validated_mark": unmarked,
        "automated_positive_counts_in_species_order": automated_counts,
        "automated_positive_rho": corr(*(automated_counts[d] for d in deployments)),
        "untied_permutation_threshold_hits": sum(corr(range(4), p) >= .8 for p in pairs),
        "untied_permutations": len(pairs),
        "overlap_first_utc_date": min(keys).date().isoformat(),
        "overlap_last_utc_date": max(keys).date().isoformat(),
        "overlap_rows_per_deployment": len(keys),
        "overlap_included_unequal_flags_in_species_order": included_counts,
        "overlap_included_rho": corr(*(included_counts[d] for d in deployments)),
    }

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--inputs",required=True); ap.add_argument("--dates",required=True); a=ap.parse_args()
    root, dates_path=Path(a.inputs),Path(a.dates)
    if digest(dates_path)!=DATE_SHA: raise SystemExit("dates.csv SHA-256 mismatch")
    for name,sha in FILES.items():
        if digest(root/name)!=sha: raise SystemExit("worksheet SHA-256 mismatch: "+name)
    inv=list(csv.DictReader(open(dates_path,encoding="utf-8-sig",newline="")))
    held=[dt.date.fromisoformat(r["date"]) for r in inv if r["part"]=="held"]
    eligible={(r["site"],r["date"]) for r in inv if r["part"]=="dev" and all(abs((dt.date.fromisoformat(r["date"])-h).days)>2 for h in held)}
    raw=[]
    for name in FILES:
        deployment=name.split("_")[0]; site=name.rsplit("_",1)[1].split(".")[0]
        with open(root/name,encoding="utf-8-sig",newline="") as f:
            reader=csv.DictReader(f); headers=reader.fieldnames or []
            auto={sp:[k for k in headers if k.startswith("Automated"+sp+"(")] for sp in SPECIES}
            if any(len(v)!=1 or "Validated"+sp not in headers for sp,v in auto.items()): raise SystemExit("common species columns missing/ambiguous: "+name)
            for row in reader:
                t=date_time(row["Time(UTC)"]); day=t.date().isoformat()
                if (site,day) not in eligible: continue
                hour=t.replace(minute=0,second=0,microsecond=0,tzinfo=None)
                vals={}
                for sp in SPECIES:
                    vals[sp]=(row["Validated"+sp].strip(),row[auto[sp][0]].strip())
                    if any(v and v not in ("0","1") for v in vals[sp]): raise SystemExit("non-binary value in "+name)
                raw.append((site,hour,deployment,day,vals))
    keys=Counter((x[0],x[1]) for x in raw)
    overlap_keys={key for key, count in keys.items() if count>1}
    rows=[x for x in raw if (x[0],x[1]) not in overlap_keys]
    if len(raw)!=1704 or sum(n>1 for n in keys.values())!=192 or len(rows)!=1320: raise SystemExit("frozen row inventory mismatch")
    def summarize(deployment,site,min_n):
        out={}
        for sp in SPECIES:
            cells=Counter(); n=miss=0
            for s,h,d,day,vals in rows:
                if d!=deployment or (site and s!=site): continue
                v,a0=vals[sp]
                if not v or not a0: miss+=1; continue
                n+=1; cells[(int(v),int(a0))]+=1
            if n<min_n: raise SystemExit("insufficient complete pairs: "+deployment+" "+site+" "+sp)
            out[sp]={"n":n,"missing":miss,"unequal_flags":cells[(0,1)]+cells[(1,0)],"rate":(cells[(0,1)]+cells[(1,0)])/n,"validated0_auto0":cells[(0,0)],"validated0_auto1":cells[(0,1)],"validated1_auto0":cells[(1,0)],"validated1_auto1":cells[(1,1)]}
        return out
    prim={d:summarize(d,"BLE",50) for d in ("ADEON3","ADEON4")}
    sav={d:summarize(d,"SAV",1) for d in ("ADEON3","ADEON4")}
    obs=corr([prim["ADEON3"][s]["rate"] for s in SPECIES],[prim["ADEON4"][s]["rate"] for s in SPECIES])
    if obs is None: raise SystemExit("observed BLE correlation undefined")
    groups={d:defaultdict(list) for d in ("ADEON3","ADEON4")}
    for s,h,d,day,vals in rows:
        if s!="BLE": continue
        groups[d][day].append(vals)
    if any(len(groups[d])<5 for d in groups): raise SystemExit("fewer than five BLE date clusters")
    rng=random.Random(SEED); bs=[]
    for _ in range(DRAWS):
        rates=[]
        for dep in ("ADEON3","ADEON4"):
            days=sorted(groups[dep]); sampled=[rng.choice(days) for _ in days]; unequal=Counter(); n=Counter()
            for day in sampled:
                for vals in groups[dep][day]:
                    for sp in SPECIES:
                        v,a0=vals[sp]
                        if v and a0:
                            n[sp]+=1; unequal[sp]+=int(v!=a0)
            rates.append([unequal[sp]/n[sp] for sp in SPECIES])
        bs.append(corr(*rates))
    lodo=[]
    for drop_dep in ("ADEON3","ADEON4"):
        for drop_day in sorted(groups[drop_dep]):
            rates=[]
            for dep in ("ADEON3","ADEON4"):
                unequal=Counter(); n=Counter()
                for site,h,d,day,vals in rows:
                    if site!="BLE" or d!=dep or (d==drop_dep and day==drop_day): continue
                    for sp in SPECIES:
                        v,a0=vals[sp]
                        if v and a0: n[sp]+=1; unequal[sp]+=int(v!=a0)
                rates.append([unequal[sp]/n[sp] for sp in SPECIES])
            lodo.append({"omitted_deployment":drop_dep,"omitted_date":drop_day,"rho":corr(*rates)})
    defined=[x for x in bs if x is not None]; undefined=len(bs)-len(defined)
    interval=[quantile(defined,.025),quantile(defined,.975)] if defined else [None,None]
    original_threshold_met = (undefined/DRAWS <= .05 and obs >= .8
                              and interval[0] is not None and interval[0] > 0)
    diagnostics = review_diagnostics(raw, overlap_keys, prim)
    result={"plan_commits":["306f278013655a9647381ce431939499b9e27b91","376f2b552c41d45b3e3bb765091c5c5b9e2ae4f5","6c675305b8f05fdcbb820d6018978a7697a064c0"],"inventory":{"eligible_rows_before_overlap_removal":len(raw),"overlap_keys_removed":sum(1 for n in keys.values() if n>1),"unique_hours":len(rows),"date_clusters":len({x[3] for x in rows})},"primary_ble":{"ADEON3":prim["ADEON3"],"ADEON4":prim["ADEON4"],"species_order":list(SPECIES),"rho":obs},"descriptive_sav":{"ADEON3":sav["ADEON3"],"ADEON4":sav["ADEON4"],"rho":corr([sav["ADEON3"][s]["rate"] for s in SPECIES],[sav["ADEON4"][s]["rate"] for s in SPECIES])},"bootstrap":{"draws":DRAWS,"seed":SEED,"undefined":undefined,"defined":len(defined),"undefined_fraction":undefined/DRAWS,"percentile_95":[round(x,12) if x is not None else None for x in interval]},"leave_one_date_cluster_out":{"n":len(lodo),"min_rho":min(x["rho"] for x in lodo),"max_rho":max(x["rho"] for x in lodo),"nonpositive":sum(x["rho"] is None or x["rho"]<=0 for x in lodo),"values":lodo},"original_numeric_threshold_met":original_threshold_met,"after_scoring_diagnostics":diagnostics,"verdict":"INCONCLUSIVE"}
    print(json.dumps(result,indent=2,sort_keys=True))
if __name__=="__main__": main()
