from pathlib import Path
from statistics import mean
from decimal import Decimal
from fractions import Fraction as F
import alt
import check_matched as check
from collections import defaultdict
import two_listeners as old
import sys
data=Path(sys.argv[1])
csv=data/'retagged.csv'
mats=data/'S06'
marks={r.line:r for r in old.load(csv)}
traces={}
def fmt(x):return round(float(x)*100,6)
def gains(q):
 g={d:mean(F(hit)-ctrl for hit,ctrl in v) for d,v in q.items()}
 print('n/hits/ctrl',[(len(v),sum(x[0] for x in v),fmt(mean(x[1] for x in v))) for d,v in q.items()])
 print('byday',[fmt(x) for x in g.values()],'mean',fmt(mean(g.values())),'omit',[fmt(mean(v for k,v in g.items() if k != d)) for d in g])
 print('rates',fmt(mean(mean(x[0] for x in a) for a in q.values())),fmt(mean(mean(x[1] for x in a) for a in q.values())))
for ms in (2,1,5,10):
 print('Tolerance',ms)
 raw=alt.select(csv,Decimal(ms)/1000)
 pairs={(i,j):(marks[i],marks[j]) for day,l,r,t,u,i,j in raw}
 if ms==2:ori=set(pairs)
 print('retained',len(ori&pairs.keys()),'of',len(ori))
 blocked=defaultdict(list)
 for pair in pairs.values():
  for m in pair:
   blocked[m.tag].append(check.anchor(m))
   if m.tag not in traces:traces[m.tag]=check.read(mats,m)
 matched=set()
 base=defaultdict(list)
 new=defaultdict(list)
 count=0
 for ij,pair in pairs.items():
  day=pair[0].day
  hit=check.score(pair,traces,0)['pitch']
  b=[alt.flags(mats,mark.tag[2:],mark.onset) for mark in pair]
  if all(b):
   assert hit==int(all(z[0,0] for z in b))
   base[day].append((hit,F(sum(all(z[k,0] for z in b) for k in (-12,12)),2)))
  shifts=check.choose(pair,traces,blocked)
  if shifts:
   count+=len(shifts)
   matched.add(ij)
   new[day].append((hit,F(sum(check.score(pair,traces,s)['pitch'] for s in shifts),len(shifts))))
 if ms==2:matched_ori=matched
 print('base:',sum(map(len,base.values())),sum(x[0] for day in base.values() for x in day),list(base))
 gains(base)
 print('new:',len(matched),sum(x[0] for day in new.values() for x in day),list(new),'total controls',count,'retained',len(matched&matched_ori))
 gains(new)
