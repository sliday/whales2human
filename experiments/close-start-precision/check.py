# Independent recount: numeric-microsecond bins and date-level accumulators.
import csv, hashlib, re, sys
from collections import defaultdict
from pathlib import Path
PIN='1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
raw=Path(sys.argv[1]).read_bytes(); assert hashlib.sha256(raw).hexdigest()==PIN
rows=list(csv.DictReader(raw.decode('utf-8-sig').splitlines()))
date_by_tag={x.split('\t')[0]:x.split('\t')[1] for x in Path('experiments/s01-recording-dates.tsv').read_text().splitlines()[1:] if x}
# Build per-record sorted call arrays and mark candidate adjacent cross-role pairs.
byrec=defaultdict(list)
for idx,r in enumerate(rows,2):
 r['_row']=idx; r['_tag']=re.match(r'(sw\d+[a-z])',r['REC']).group(1); r['_date']=date_by_tag[r['_tag']]; r['_start']=float(r['TsTo']); r['_end']=r['_start']+float(r['Duration']); byrec[r['REC']].append(r)
def isjoint(a,b):
 def split(r):
  g=[float(r.get('ICI%d'%i,'') or 0) for i in range(1,5)]
  return int(float(r['nClicks']))==5 and all(.200<=x<=.320 for x in g[:2]) and all(.100<=x<=.200 for x in g[2:]) and sum(g[:2])>=1.4*sum(g[2:])
 return split(a) and split(b)
def same(x,y):
 n=int(float(x['nClicks']))
 return n==int(float(y['nClicks'])) and all(abs(float(x.get('ICI%d'%i,'') or 0)-float(y.get('ICI%d'%i,'') or 0))<.003 for i in range(1,n))
def candidates(rs):
 rs.sort(key=lambda z:(z['_start'],z['_row'])); history=defaultdict(list); out=[]
 for i,r in enumerate(rs):
  # adjacent pair only; once a later row arrives, its predecessor is candidate.
  history[r['Whale']].append(r)
  if i==0: continue
  a,b=rs[i-1],r
  if a['Whale']==b['Whale'] or abs(a['_start']-b['_start'])>1.5 or min(int(float(a['nClicks'])),int(float(b['nClicks'])))<2:continue
  t=min(a['_start'],b['_start'])
  def prior(role): return max((v for v in history[role] if v['_start']<t),key=lambda v:v['_start'],default=None)
  pa,pb=prior(a['Whale']),prior(b['Whale'])
  if pa is None or pb is None or pa['_end']>t or pb['_end']>t or a['_start']-pa['_start']>16 or b['_start']-pb['_start']>16:continue
  out.append((a,b,isjoint(a,b)))
 return out
allpairs=[]
for rs in byrec.values():allpairs.extend(candidates(rs))
allpairs.sort(key=lambda p:(p[0]['_tag'],p[0]['REC'],p[0]['_start']))
kept=[]
for a,b,j in allpairs:
 d=a['_date']
 if d>='2015-04-01':continue
 duplicate=any(x['_date']==d and x['_tag']!=a['_tag'] and same(x,a) and same(y,b) for x,y,_ in kept)
 if not duplicate: kept.append((a,b,j))
print('independent rows',len(rows),'candidate pairs',len(allpairs),'development dedup',len(kept))
for ms in (0,.1,1,2,5,10,20,50):
 g=defaultdict(lambda:[0,0,0,0]); ties=rev=enter=leave=bound=0
 for a,b,j in kept:
  x,y=a['_start'],b['_start']; old=x-y
  if ms:
   q=ms/1000
   x=round(x/q)*q; y=round(y/q)*q
   prior_close=abs(old)<=.250; new_close=abs(x-y)<=.250
   enter+=int(not prior_close and new_close);leave+=int(prior_close and not new_close);bound+=int(abs(abs(old)-.250)<=q)
  if x==y:ties+=1
  if old*(x-y)<-1e-14:rev+=1
  z=g[a['_date']]
  if abs(x-y)<=.250:z[0]+=int(j);z[1]+=1
  else:z[2]+=int(j);z[3]+=1
 ds=[(v[0]/v[1]-v[2]/v[3]) for v in g.values() if v[1] and v[3]]
 print('q_ms',ms,'mean_pp',round(sum(ds)/len(ds)*100,5),'ties',ties,'reversals',rev,'far_to_close',enter,'close_to_far',leave,'bound_pairs',bound,'date_counts',dict((d,tuple(v)) for d,v in sorted(g.items())))
 loo=[]
 for omitted in sorted(g):
  left=[x/j-y/k for d,(x,j,y,k) in g.items() if d!=omitted and j and k]
  if left:loo.append((omitted,round(sum(left)/len(left)*100,5)))
 print('leave_one_date_out_pp',loo)
