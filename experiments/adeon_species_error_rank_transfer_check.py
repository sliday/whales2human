"""Independent standard-library recount for T-2070; does not import the scorer."""
import argparse,csv,datetime,hashlib,json,math,random
from collections import Counter,defaultdict
from itertools import permutations
from pathlib import Path

SP=["SpermWhale","PorpoiseKogia","DolphinClick","DolphinWhistle"]
PIN={
"ADEON3_2018-11_BLE.csv":"ee4af8fe2342b33f6733c93ab237b010f13b383f0c2536c98e1be0f8406bf047",
"ADEON3_2018-11_SAV.csv":"2438cd0d5dc01a4fbdef7e58c6b16d791b74154054eba10f66af5e5477525960",
"ADEON4_2019-10_BLE.csv":"11893f45ba8ba0ec2cb4c26a64c42cb54bdd54c6e99dca7479f9af1765f86a6b",
"ADEON4_2019-10_SAV.csv":"716fd2f324ddbe43481a3026cd37177801e7cda9cace84f4db3664a7148b544b"}
DATE_PIN="ccdeff6202496391d4bf63a02b21dca0a54322ca935405f9e9f64faebf9cbeb6"

def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for block in iter(lambda:f.read(1048576),b""):h.update(block)
 return h.hexdigest()
def stamp(s):
 s=s.strip().replace("Z","+00:00")
 try:return datetime.datetime.fromisoformat(s)
 except ValueError:return datetime.datetime.strptime(s,"%Y-%m-%d %H:%M")
def avg_ranks(v):
 pairs=sorted((x,i) for i,x in enumerate(v)); ans=[0.0]*len(v); lo=0
 while lo<len(pairs):
  hi=lo+1
  while hi<len(pairs) and pairs[hi][0]==pairs[lo][0]:hi+=1
  rank=(lo+1+hi)/2.0
  for _,idx in pairs[lo:hi]:ans[idx]=rank
  lo=hi
 return ans
def rho(a,b):
 ra,rb=avg_ranks(a),avg_ranks(b)
 da=[x-sum(ra)/len(ra) for x in ra]; db=[x-sum(rb)/len(rb) for x in rb]
 xx=sum(x*x for x in da); yy=sum(y*y for y in db)
 if xx==0 or yy==0:return None
 return sum(x*y for x,y in zip(da,db))/math.sqrt(xx*yy)
def pct(x,p):
 x=sorted(x); pos=(len(x)-1)*p; j=int(pos); return x[j]+(x[min(j+1,len(x)-1)]-x[j])*(pos-j)
def independent_diagnostics(allrows, rows):
 removed = defaultdict(list)
 for row in allrows:
  removed[row["key"]].append(row["dep"])
 overlap = [key for key, deps in removed.items() if len(deps)>1]
 if any(site != "BLE" or sorted(removed[site, hour]) != ["ADEON3", "ADEON4"] for site, hour in overlap):
  raise SystemExit("FAIL overlap provenance")
 automated = defaultdict(Counter)
 mismatched = defaultdict(Counter)
 paired_counts = Counter()
 for cohort, selected in (("retained", rows), ("all", allrows)):
  for row in selected:
   if row["site"] != "BLE":continue
   for species, (v, a) in row["v"].items():
    if not (v and a):continue
    if cohort == "retained":
     paired_counts[v+a] += 1
     automated[row["dep"]][species] += a == "1"
    else:
     mismatched[row["dep"]][species] += v != a
 auto = {dep:[counts[sp] for sp in SP] for dep, counts in sorted(automated.items())}
 both = {dep:[counts[sp] for sp in SP] for dep, counts in sorted(mismatched.items())}
 orders = tuple(permutations(range(4)))
 return {
  "ble_unequal_flags": paired_counts["01"]+paired_counts["10"],
  "ble_automated_positive_without_validated_mark": paired_counts["01"],
  "automated_positive_counts_in_species_order": auto,
  "automated_positive_rho": rho(*auto.values()),
  "untied_permutation_threshold_hits": sum(sum((i-j)**2 for i,j in enumerate(order))<=2 for order in orders),
  "untied_permutations": len(orders),
  "overlap_first_utc_date": min(hour for _, hour in overlap).date().isoformat(),
  "overlap_last_utc_date": max(hour for _, hour in overlap).date().isoformat(),
  "overlap_rows_per_deployment": len(overlap),
  "overlap_included_unequal_flags_in_species_order": both,
  "overlap_included_rho": rho(*both.values()),
 }

def main():
 ap=argparse.ArgumentParser();ap.add_argument("--inputs",required=True);ap.add_argument("--dates",required=True);ap.add_argument("--primary",required=True);a=ap.parse_args(); root=Path(a.inputs); dp=Path(a.dates)
 if sha(dp)!=DATE_PIN:raise SystemExit("FAIL dates hash")
 for name,h in PIN.items():
  if sha(root/name)!=h:raise SystemExit("FAIL source hash "+name)
 inventory=list(csv.DictReader(open(dp,encoding="utf-8-sig",newline="")))
 held=[datetime.date.fromisoformat(z["date"]) for z in inventory if z["part"]=="held"]
 keep={(z["site"],z["date"]) for z in inventory if z["part"]=="dev" and min([abs((datetime.date.fromisoformat(z["date"])-q).days) for q in held] or [999])>2}
 allrows=[]
 for name in PIN:
  dep=name.split("_")[0];site=name.rsplit("_",1)[1].split(".")[0]
  with open(root/name,encoding="utf-8-sig",newline="") as f:
   reader=csv.DictReader(f);fields=reader.fieldnames or []
   auto={s:next((c for c in fields if c.startswith("Automated"+s+"(")),None) for s in SP}
   if any(auto[s] is None or "Validated"+s not in fields for s in SP):raise SystemExit("FAIL columns "+name)
   for row in reader:
    t=stamp(row["Time(UTC)"]);day=t.date().isoformat()
    if (site,day) not in keep:continue
    values={}
    for s in SP:
     v=row["Validated"+s].strip();w=row[auto[s]].strip()
     if (v and v not in ("0","1")) or (w and w not in ("0","1")):raise SystemExit("FAIL binary values")
     values[s]=(v,w)
    allrows.append({"key":(site,t.replace(minute=0,second=0,microsecond=0,tzinfo=None)),"site":site,"dep":dep,"day":day,"v":values})
 counts=Counter(x["key"] for x in allrows);rows=[x for x in allrows if counts[x["key"]]==1]
 if (len(allrows),sum(v>1 for v in counts.values()),len(rows))!=(1704,192,1320):raise SystemExit("FAIL frozen inventory")
 def counts_for(dep,site,min_n):
  out={}
  for s in SP:
   cell=Counter(); n=missing=0
   for x in rows:
    if x["dep"]!=dep or (site and x["site"]!=site):continue
    v,w=x["v"][s]
    if not v or not w:missing+=1;continue
    n+=1;cell[v+w]+=1
   if n<min_n:raise SystemExit("FAIL support")
   bad=cell["01"]+cell["10"]
   out[s]={"n":n,"missing":missing,"unequal_flags":bad,"rate":bad/n,"validated0_auto0":cell["00"],"validated0_auto1":cell["01"],"validated1_auto0":cell["10"],"validated1_auto1":cell["11"]}
  return out
 p={d:counts_for(d,"BLE",50) for d in ("ADEON3","ADEON4")}; sav={d:counts_for(d,"SAV",1) for d in ("ADEON3","ADEON4")}
 observed=rho([p["ADEON3"][s]["rate"] for s in SP],[p["ADEON4"][s]["rate"] for s in SP])
 bydate={d:defaultdict(list) for d in ("ADEON3","ADEON4")}
 for x in rows:
  if x["site"]=="BLE":bydate[x["dep"]][x["day"]].append(x["v"])
 rng=random.Random(20261223); vals=[];undefined=0
 for _ in range(10000):
  rates=[]
  for d in ("ADEON3","ADEON4"):
   ds=sorted(bydate[d]); sample=[ds[rng.randrange(len(ds))] for __ in ds];bad=Counter();den=Counter()
   for day in sample:
    for row in bydate[d][day]:
     for s in SP:
      v,w=row[s]
      if v and w:den[s]+=1;bad[s]+=v!=w
   rates.append([bad[s]/den[s] for s in SP])
  z=rho(*rates)
  if z is None:undefined+=1
  else:vals.append(z)
 lo,hi=(pct(vals,.025),pct(vals,.975)) if vals else (None,None)
 lodo=[]
 for drop_dep in ("ADEON3","ADEON4"):
  for drop_day in sorted(bydate[drop_dep]):
   rates=[]
   for d in ("ADEON3","ADEON4"):
    bad=Counter();den=Counter()
    for x in rows:
     if x["site"]!="BLE" or x["dep"]!=d or (d==drop_dep and x["day"]==drop_day):continue
     for s in SP:
      v,w=x["v"][s]
      if v and w:den[s]+=1;bad[s]+=v!=w
    rates.append([bad[s]/den[s] for s in SP])
   lodo.append((drop_dep,drop_day,rho(*rates)))
 primary=json.load(open(a.primary,encoding="utf-8"));checks=0
 inventory_expected = {"eligible_rows_before_overlap_removal":len(allrows), "overlap_keys_removed":sum(n>1 for n in counts.values()),
                       "unique_hours":len(rows), "date_clusters":len({row["day"] for row in rows})}
 if primary["inventory"] != inventory_expected:raise SystemExit("FAIL inventory comparison")
 checks+=1
 def close(x,y,tol=1e-12):return (x is None and y is None) or (x is not None and y is not None and abs(x-y)<=tol)
 for dep,site,ours,theirs in [(d,"BLE",p[d],primary["primary_ble"][d]) for d in p]+[(d,"SAV",sav[d],primary["descriptive_sav"][d]) for d in sav]:
  for s in SP:
   for k in ("n","missing","unequal_flags","validated0_auto0","validated0_auto1","validated1_auto0","validated1_auto1"):
    if ours[s][k]!=theirs[s][k]:raise SystemExit("FAIL table "+dep+" "+site+" "+s+" "+k)
    checks+=1
   if not close(ours[s]["rate"],theirs[s]["rate"]):raise SystemExit("FAIL rate")
   checks+=1
 if not close(rho([sav["ADEON3"][s]["rate"] for s in SP],[sav["ADEON4"][s]["rate"] for s in SP]),primary["descriptive_sav"]["rho"]):raise SystemExit("FAIL SAV rho")
 checks+=1
 for key,val in [("rho",observed)]:
  if not close(val,primary["primary_ble"][key]):raise SystemExit("FAIL observed rho")
  checks+=1
 if undefined!=primary["bootstrap"]["undefined"] or not close(lo,primary["bootstrap"]["percentile_95"][0]) or not close(hi,primary["bootstrap"]["percentile_95"][1]):raise SystemExit("FAIL bootstrap")
 checks+=3
 if len(lodo)!=primary["leave_one_date_cluster_out"]["n"] or not close(min(x[2] for x in lodo),primary["leave_one_date_cluster_out"]["min_rho"]) or not close(max(x[2] for x in lodo),primary["leave_one_date_cluster_out"]["max_rho"]) or any(x[2] is None or x[2]<=0 for x in lodo):raise SystemExit("FAIL date deletion diagnostic")
 checks+=1
 diagnostic = independent_diagnostics(allrows, rows)
 if diagnostic != primary["after_scoring_diagnostics"]:raise SystemExit("FAIL after-scoring diagnostics")
 numerical = undefined <= 500 and observed is not None and observed >= .8 and lo is not None and lo > 0
 if numerical != primary["original_numeric_threshold_met"] or primary["verdict"] != "INCONCLUSIVE":
  raise SystemExit("FAIL corrected interpretation or historical threshold")
 checks+=len(diagnostic)+2
 print(json.dumps({"independent_check":"PASS","checks":checks,"date_deletions":len(lodo),"date_deletion_min":min(x[2] for x in lodo),"date_deletion_max":max(x[2] for x in lodo),"inventory":[len(allrows),sum(v>1 for v in counts.values()),len(rows)],"ble_date_clusters":{d:len(bydate[d]) for d in bydate},"rho":observed,"bootstrap_undefined":undefined,"bootstrap_interval":[lo,hi],"after_scoring_diagnostics":diagnostic,"verdict":"INCONCLUSIVE"},indent=2))
if __name__=="__main__":main()
