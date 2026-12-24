"""Counts-only full-source mirror diagnostic; not part of the analytic score."""
import argparse,csv,hashlib
from collections import defaultdict,Counter
from decimal import Decimal,ROUND_HALF_EVEN
from pathlib import Path
PIN='1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
MAP={k:'2014-04-16' for k in ('sw106a','sw106b')}|{k:'2014-04-24' for k in ('sw114a','sw114b')}|{k:'2014-04-29' for k in ('sw119a','sw119b')}|{'sw061b':'2015-03-02'}|{k:'2015-03-19' for k in ('sw078a','sw078b','sw078c')}|{'sw085a':'2015-03-26'}|{k:'2015-03-31' for k in ('sw090a','sw090b')}|{k:'2015-04-01' for k in ('sw091a','sw091b')}|{'sw097a':'2015-04-07'}|{k:'2015-04-10' for k in ('sw100a','sw100b')}|{'sw115b':'2016-04-24'}|{k:'2016-05-12' for k in ('sw133a','sw133b')}|{'sw134a':'2016-05-13'}
def ns(s):return int((Decimal(s)*Decimal(10**9)).to_integral_value(rounding=ROUND_HALF_EVEN))
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--s01',required=True,type=Path);a=ap.parse_args();p=a.s01
 if hashlib.sha256(p.read_bytes()).hexdigest()!=PIN:raise ValueError('input hash mismatch')
 rows=[];bad=defaultdict(set);role_counts=Counter()
 with p.open(encoding='utf-8-sig',newline='') as f:
  for line,r in enumerate(csv.DictReader(f),2):
   tag=r['REC'][:6];role=int(r['Whale']);role_counts[role]+=1;n=int(r['nClicks']);seq=[ns(r['TsTo'])]
   for j in range(1,n):seq.append(seq[-1]+ns(r[f'ICI{j}']))
   rows.append((r['REC'],tag,MAP[tag],role,line,seq,[seq[i+1]-seq[i] for i in range(n-1)]))
   if role not in range(1,6):bad[r['REC']].add(role)
 recs=defaultdict(list)
 for r in rows:recs[r[0]].append(r)
 badids={rec for rec in recs if any(r[3] not in range(1,6) for r in recs[rec])};excluded=sum(len(recs[x]) for x in badids)
 adj=[set() for _ in rows];edges=0;days=defaultdict(list)
 for i,r in enumerate(rows):days[r[2]].append(i)
 for ids in days.values():
  for z,i in enumerate(ids):
   for j in ids[z+1:]:
    x,y=rows[i],rows[j]
    if x[1]!=y[1] and len(x[6])==len(y[6]) and all(abs(q-w)<=2_000_000 for q,w in zip(x[6],y[6])):
     adj[i].add(j);adj[j].add(i);edges+=1
 seen=set();safe=amb=copyrows=ambrows=safegaps=ambgaps=0
 for i in range(len(rows)):
  if i in seen or not adj[i]:continue
  todo=[i];seen.add(i);comp=[]
  while todo:
   q=todo.pop();comp.append(q)
   for j in adj[q]:
    if j not in seen:seen.add(j);todo.append(j)
  tags=[rows[j][1] for j in comp]
  if len(tags)!=len(set(tags)):
   amb+=1;ambrows+=len(comp);ambgaps+=sum(max(0,len(rows[j][5])-2) for j in comp)
  else:
   safe+=1;copyrows+=len(comp)-1
   counts=[max(0,len(rows[j][5])-2) for j in comp]
   safegaps+=sum(counts)-max(counts)
 totalpairs=sum(max(0,len(r[5])-2) for r in rows)
 print('source_sha256',PIN,'rows',len(rows),'source_gap_pairs',totalpairs,'tag_counts',sorted(Counter(r[1] for r in rows).items()))
 print('role_counts',sorted(role_counts.items()),'invalid_role_rows',sum(v for k,v in role_counts.items() if k not in range(1,6)),'invalid_RECs',len(badids),'whole_REC_rows_excluded',excluded)
 for rec in sorted(badids):
  group=recs[rec]
  print('invalid_REC',rec,'rows',len(group),'invalid_role_rows',sum(r[3] not in range(1,6) for r in group),'source_gap_pairs',sum(max(0,len(r[5])-2) for r in group))
 print('duplicate_candidates',edges,'safe_components',safe,'safe_copies_removed',copyrows,'ambiguous_components',amb,'ambiguous_rows',ambrows,'safe_copy_gap_pairs_removed',safegaps,'ambiguous_gap_pairs_excluded',ambgaps,'all_removed_rows',copyrows+ambrows,'all_removed_gap_pairs',safegaps+ambgaps)
 print('invalid_REC_ids',','.join(sorted(badids)))
if __name__=='__main__':main()
