#!/usr/bin/env python3
"""Independent standard-library recount of the S02 profile-transfer score."""
import argparse, collections, csv, datetime, hashlib, json, math, random
from pathlib import Path
EXPECTED="96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
p=argparse.ArgumentParser();p.add_argument('--input',required=True);a=p.parse_args();src=Path(a.input)
assert hashlib.sha256(src.read_bytes()).hexdigest()==EXPECTED
# Independent recount: aggregate source rows to ordered target/donor form lists.
records=[];seen=set()
with src.open(encoding='utf-8-sig',newline='') as f:
 for r in csv.DictReader(f):
  try:d=datetime.date.fromisoformat(r['date'].strip());n=int(r['nclicks']);yr=int(r['year'])
  except (ValueError,AttributeError):continue
  area,clan,form=(r[x].strip() for x in ('loc','clan_name','coda_type'))
  if d.year!=yr or not area or not clan or not form or clan=="#N/A" or form=="#N/A" or n not in range(3,11):continue
  key=(d,r['grpvar'].strip(),r['coda_number'].strip())
  if key in seen:continue
  seen.add(key);records.append((d,area,clan,form))
forms=sorted({r[3] for r in records}); k=len(forms); grouped=collections.defaultdict(list)
for x in records:grouped[x[:3]].append(x[3])
ordered=records;targets=[]
for key in sorted(grouped):
 d,area,clan=key;target=grouped[key]
 if len(target)<20:continue
 same_place=[r[3] for r in ordered if r[0]<d and r[1]==area and r[2]!=clan]
 same_clan=[r[3] for r in ordered if r[0]<d and r[2]==clan and r[1]!=area]
 if len(same_place)<50 or len(same_clan)<50:continue
 targets.append((key,target,same_place,same_clan))
rng=random.Random(20261223); perdate=collections.defaultdict(list)
formweights=collections.defaultdict(lambda:collections.defaultdict(list))
formcontrib=collections.defaultdict(lambda:collections.defaultdict(list))
for (d,area,clan),target,pool_a,pool_c in targets:
 m=min(200,len(pool_a),len(pool_c)); accum=[0.,0.]; counts_target=collections.Counter(target); fd=collections.Counter()
 for draw in range(200):
  for arm,pool in enumerate((pool_a,pool_c)):
   sample=rng.sample(pool,m); counts=collections.Counter(sample)
   accum[arm]+=sum(math.log((m+.5*k)/(counts[t]+.5)) for t in target)/len(target)
   if arm==0: ca=counts
   else: cc=counts
  for form in counts_target:
   fd[form]+=-math.log((ca[form]+.5)/(m+.5*k))+math.log((cc[form]+.5)/(m+.5*k))
 perdate[d].append((accum[0]-accum[1])/200)
 for form,n in counts_target.items():
  weight=n/len(target); contribution=weight*fd[form]/200
  formweights[d][form].append(weight);formcontrib[d][form].append(contribution)
dates=sorted(perdate); ds=[sum(perdate[d])/len(perdate[d]) for d in dates]; observed=sum(ds)/len(ds)
brng=random.Random(20261224); bs=[]
for _ in range(10000):
 bs.append(sum(ds[brng.randrange(len(ds))] for _ in dates)/len(dates))
bs.sort()
def pct(q):
 pos=(len(bs)-1)*q;i=int(pos);j=min(i+1,len(bs)-1);w=pos-i;return bs[i]*(1-w)+bs[j]*w
omit=[sum(v for i,v in enumerate(ds) if i!=j)/(len(ds)-1) for j in range(len(ds))]
summary={}
for form in forms:
 weight=sum(sum(formweights[d].get(form,[]))/len(perdate[d]) for d in dates)/len(dates)
 contribution=sum(sum(formcontrib[d].get(form,[]))/len(perdate[d]) for d in dates)/len(dates)
 summary[form]={'weight':weight,'conditional_delta':contribution/weight if weight else None,'contribution':contribution}
reconstructed=sum(v['contribution'] for v in summary.values())
weight_total=sum(v['weight'] for v in summary.values())
assert math.isclose(weight_total,1.0,rel_tol=1e-12,abs_tol=1e-12),weight_total
assert math.isclose(reconstructed,observed,rel_tol=1e-12,abs_tol=1e-12),(reconstructed,observed)
print(json.dumps({'sha256':EXPECTED,'retained_rows':len(records),'forms':k,'cells':len(targets),'dates':len(dates),'areas':len({x[0][1] for x in targets}),'mean_delta':observed,'ci':[pct(.025),pct(.975)],'omit_range':[min(omit),max(omit)],'positive_dates':sum(x>0 for x in ds),'negative_dates':sum(x<0 for x in ds),'form_weight_sum':weight_total,'form_reconstruction':reconstructed,'form_summary':summary},indent=2))
