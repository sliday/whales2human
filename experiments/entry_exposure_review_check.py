"""Independent CSV-reader and arithmetic reproduction for review scorer."""
import argparse,csv,hashlib,random
from bisect import bisect_right
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

PIN='1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
MAP={k:'2014-04-16' for k in ('sw106a','sw106b')}|{k:'2014-04-24' for k in ('sw114a','sw114b')}|{k:'2014-04-29' for k in ('sw119a','sw119b')}|{'sw061b':'2015-03-02'}|{k:'2015-03-19' for k in ('sw078a','sw078b','sw078c')}|{'sw085a':'2015-03-26'}|{k:'2015-03-31' for k in ('sw090a','sw090b')}|{k:'2015-04-01' for k in ('sw091a','sw091b')}|{'sw097a':'2015-04-07'}|{k:'2015-04-10' for k in ('sw100a','sw100b')}|{'sw115b':'2016-04-24'}|{k:'2016-05-12' for k in ('sw133a','sw133b')}|{'sw134a':'2016-05-13'}
PREF=set('sw106a sw114b sw119a sw061b sw078a sw085a sw090a sw091b sw097a sw100b sw115b sw133a sw134a'.split())
DEV='2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 2015-03-31'.split(); LATE='2015-04-01 2015-04-07 2015-04-10 2016-04-24 2016-05-12 2016-05-13'.split()
def rnd(s):
 q=Fraction(Decimal(s))*10**9; z,r=divmod(q.numerator,q.denominator)
 return z+(r*2>q.denominator or r*2==q.denominator and z%2==1)
def read(p):
 b=p.read_bytes(); assert hashlib.sha256(b).hexdigest()==PIN
 out=[];bad=set()
 with p.open(encoding='utf-8-sig',newline='') as f:
  rd=csv.reader(f); h=next(rd); ix={v:i for i,v in enumerate(h)}
  for line,row in enumerate(rd,2):
   tag=row[ix['REC']][:6]
   if tag not in MAP: continue
   try:
    role=int(row[ix['Whale']]); n=int(row[ix['nClicks']]); t=rnd(row[ix['TsTo']]); seq=[t]
    if role not in range(1,6) or n<1: raise ValueError()
    for j in range(1,n):
     g=rnd(row[ix[f'ICI{j}']]);
     if g<=0: raise ValueError()
     seq.append(seq[-1]+g)
   except Exception: bad.add(row[ix['REC']]); continue
   out.append((row[ix['REC']],tag,MAP[tag],role,line,seq,[seq[i+1]-seq[i] for i in range(len(seq)-1)]))
 return [r for r in out if r[0] not in bad]
def dedup(rows):
 adj=[set() for _ in rows]; ed=0; dates=defaultdict(list)
 for i,r in enumerate(rows): dates[r[2]].append(i)
 for ids in dates.values():
  for x,i in enumerate(ids):
   for j in ids[x+1:]:
    a,b=rows[i],rows[j]
    if a[1]!=b[1] and len(a[6])==len(b[6]) and all(abs(c-d)<=2_000_000 for c,d in zip(a[6],b[6])):
     adj[i].add(j);adj[j].add(i);ed+=1
 seen=set(); remove=set();safe=amb=later=0
 for i in range(len(rows)):
  if i in seen or not adj[i]:continue
  todo=[i];seen.add(i); comp=[]
  while todo:
   z=todo.pop();comp.append(z)
   for k in adj[z]:
    if k not in seen:seen.add(k);todo.append(k)
  tags=[rows[k][1] for k in comp]
  if len(tags)!=len(set(tags)):amb+=1;remove.update(comp);continue
  safe+=1; keep=min(comp,key=lambda k:(rows[k][1] not in PREF,rows[k][1],rows[k][4]))
  for k in comp:
   if k!=keep:remove.add(k);later+=1
 return [r for i,r in enumerate(rows) if i not in remove],ed,safe,amb,later
def build(rows):
 rr=defaultdict(list)
 for r in rows:rr[r[0]].append(r)
 cs=[];tr={};win={}
 for rec,g in rr.items():
  ts=[t for r in g for t in r[5]]; start=min(ts);span=max(ts)-start;win[rec]=(start,span)
  for role in {r[3] for r in g}:
   tr[rec,role]=[t for r in g if r[3]!=role for t in r[5]]
  for r in g:
   for k in range(len(r[5])-2):
    a,b,c=r[5][k:k+3];cs.append((r[2],rec,r[3],r[4],k+1,a,b,b-a,c-b,c-2*b+a))
 return cs,tr,win
def flags(cs,tr,win,off=None):
 ss={}
 for key,seq in tr.items():
  t,span=win[key[0]];d=0 if off is None else off.get(key,0);ss[key]=sorted(t+((x-t+d)%span) if span else x for x in seq)
 return {(c[3],c[4]):(lambda s,i:i<len(s) and s[i]<c[6])(ss[c[1],c[2]],bisect_right(ss[c[1],c[2]],c[5])) for c in cs}
def match(cs,fl):
 es=[c for c in cs if fl[c[3],c[4]]]; no=[c for c in cs if not fl[c[3],c[4]]]; edges=[]
 for a in es:
  for b in no:
   if (a[1],a[2],a[4])==(b[1],b[2],b[4]) and abs(a[7]-b[7])*10<=max(a[7],b[7]):edges.append((abs(a[5]-b[5]),abs(a[7]-b[7]),a[3],b[3],a,b))
 useda=set();usedb=set();ps=[]
 for _,_,_,_,a,b in sorted(edges):
  if (a[3],a[4]) not in useda and (b[3],b[4]) not in usedb:useda.add((a[3],a[4]));usedb.add((b[3],b[4]));ps.append((a,b))
 ps.sort(key=lambda z:(z[0][0],z[0][1],z[0][2],z[0][3],z[0][4],z[1][3],z[1][4]))
 return ps,len(es)-len(useda),len(no)-len(usedb)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--s01',required=True,type=Path);ap.add_argument('--shifts',type=int,default=9999);ap.add_argument('--seed',type=int,default=26122304);a=ap.parse_args()
 rows=read(a.s01);keep,edges,safe,amb,later=dedup(rows);cs,tr,win=build(keep);fl=flags(cs,tr,win)
 print('CHECK rows',len(rows),'edges',edges,'safe',safe,'ambiguous',amb,'later',later,'primary_rows',len(keep),'primary_cases',len(cs))
 for name,dates,seed in [('development',DEV,a.seed),('later',LATE,a.seed+1)]:
  subset=[c for c in cs if c[0] in dates];ps,ue,uc=match(subset,fl);per=defaultdict(list)
  for e,c in ps:per[e[0]].append(e[9]-c[9])
  observed=sum((Fraction(sum(per[d]),len(per[d])) if per[d] else Fraction() for d in dates),Fraction())/len(dates);rng=random.Random(seed);null=[]
  for _ in range(a.shifts):
   total=Fraction()
   for d in dates:
    v=per[d];total+=Fraction(sum(x if rng.getrandbits(1) else -x for x in v),len(v)) if v else 0
   null.append(total/len(dates))
  q=sorted(null);med=q[(a.shifts-1)//2];p=Fraction(1+sum(x>=observed for x in null),1+a.shifts)
  print('CHECK_PAIR',name,'pairs',len(ps),'unmatched',ue,uc,'O_M_E_ms',*[round(float(x/1e6),9) for x in (observed,med,observed-med)],'p',float(p))
  # Independently rebuild the whole-REC conditional shift null.
  rng=random.Random(seed);valid=[];attempt=0; cap=a.shifts*1000
  while len(valid)<a.shifts and attempt<cap:
   attempt+=1;off={k:(rng.randrange(1,win[k[0]][1]) if win[k[0]][1]>=2 else 0) for k in sorted(tr)};ff=flags(subset,tr,win,off); perdate=defaultdict(lambda:[0,0])
   for c in subset:perdate[c[0]][int(ff[c[3],c[4]])]+=1
   if all(perdate[d][0] and perdate[d][1] for d in dates):
    v=Fraction()
    for d in dates:
     y=n=0;ys=nsum=0
     for c in subset:
      if c[0]==d:
       if ff[c[3],c[4]]:ys+=c[9];y+=1
       else:nsum+=c[9];n+=1
     v+=Fraction(ys,y)-Fraction(nsum,n)
    valid.append(v/len(dates))
  q=sorted(valid);med=q[(len(q)-1)//2]
  # Tail count against the independently computed observed whole-REC score.
  sums=Fraction()
  for d in dates:
   yes=[];no=[]
   for c in subset:
    if c[0]==d:(yes if fl[c[3],c[4]] else no).append(c[9])
   sums+=Fraction(sum(yes),len(yes))-Fraction(sum(no),len(no))
  obswhole=sums/len(dates);p=Fraction(1+sum(v>=obswhole for v in valid),1+len(valid))
  print('CHECK_WHOLE',name,'valid',len(valid),'attempts',attempt,'O_M_E_ms',*[round(float(x/1e6),9) for x in (obswhole,med,obswhole-med)],'p',float(p))
if __name__=='__main__':main()
