"""Eight prespecified tagged-receiver days. Attitude measured; named addressee and hearing not measured."""
import csv,hashlib,sys,json,math,itertools
from pathlib import Path
from decimal import Decimal as D
from collections import defaultdict,Counter
import numpy as np
from scipy.io import loadmat
from inputs import ROOT, retrieve
DUTY=[('2014-04-24','114b','JOCASTA',6*60+30),('2014-04-29','119a','SALLY',8*60+30),('2015-03-19','078a','FORK',9*60+53),('2015-03-26','085a','FORK',9*60+30),('2015-03-31','090a','PINCHY',10*60+9),('2015-04-01','091a','TBB',8*60+45),('2015-04-07','097a','TBB',6*60+25),('2015-04-10','100b','SOPH',9*60+25)]
SK={'','nan','None','NA','Unknown','unidentified'}
def dsum(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):
 with p.open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def signature(r):
 t=[D(r['TsTo'])];
 for j in range(1,int(r['nClicks'])):
  a=D(r.get('ICI'+str(j),'NaN')or 'NaN');
  if not a.is_finite() or a<=0: t=t[:1];break
  t.append(t[-1]+a)
 return (r['Whale'],tuple(v.quantize(D('0.0000001')) for v in t))
def run(data,source_manifest):
 origfile=data/'S01/sperm-whale-dialogues.csv';retfile=data/'S19A/retag.csv';assert dsum(origfile)=='1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2' and dsum(retfile)=='17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
 orig=read(origfile);retag=read(retfile);pins={r[0]:r[1]for r in csv.reader(source_manifest.open(),delimiter='\t')};out=[]
 for day,tag,name,duration in DUTY:
  fname='sw'+day[2:4]+'_'+tag+'prh10.mat';p=data/'S06'/fname;assert dsum(p)==pins[fname];src=[r for r in orig if r['REC'].startswith('sw'+tag)];ann=defaultdict(list)
  for r in retag:
   if r['Tag']=='sw'+tag:ann[signature(r)].append(r)
  freq=Counter(signature(r) for r in src);z=loadmat(p,variable_names=['fs','p','head','pitch'],squeeze_me=True);assert z['fs']==10;depth=z['p'];h=z['head'];s=z['pitch'];assert h.size==s.size==depth.size
  vec=np.stack([np.cos(h)*np.cos(s),np.sin(h)*np.cos(s),np.sin(s)],axis=1);wet=depth>10;segments=np.cumsum(np.r_[True,wet[1:]!=wet[:-1]])
  def unit(t,m):
   j=round(t*10);Q=vec[j-5:j+6];
   if len(Q)!=11 or not np.isfinite(Q).all():return None
   if m=='mean':
    v=Q.sum(0);return v/np.linalg.norm(v)
   return Q[np.argmin(np.arccos(np.clip(Q@Q.T,-1,1)).sum(1))]
  def ang(t,a,b,m='mean'):
   u,v=unit(t+a,m),unit(t+b,m);return float('nan')if u is None or v is None else float(np.rad2deg(np.arccos(np.clip(u@v,-1,1))))
  def outcome(t,shift=0,mode='mean'):
   u=t+shift;j=round(u*10);A=vec[j-90:j+91];jump=np.rad2deg(np.arccos(np.clip((A[:-1]*A[1:]).sum(1),-1,1))).max();
   if not np.isfinite(jump) or jump>30:return {'error':'tag discontinuity'}
   pre=ang(u,-6,-2,mode);post=ang(u,2,6,mode);arc=sum(ang(u,x,x+.5,mode)for x in np.arange(2.,6.,.5));
   prearc=sum(ang(u,x,x+.5,mode)for x in np.arange(-6.,-2.,.5))
   return dict(pre=round(pre,4),post=round(post,4),prearc=round(prearc,4),arc=round(arc,4),turn=bool(post>=25) if pre<=10 else None)
  allf=defaultdict(list);items=[];stats=Counter();
  for j,r in enumerate(src):
   k=signature(r);role,times=k;t=float(times[0]);end=float(times[-1]);q=ann[k];
   if role=='1' or freq[k]!=1 or len(q)!=1 or len(times)<3:continue
   q,=q;typ=q['guy_coda_type'];
   if q['Focal']!='0.0' or typ!=q['decision_tree_coda_type']or typ.strip()in SK:continue
   if q['Name']!=name:stats['wearer-name-not-in-agreement']+=1;continue
   sec=r['REC'];idx=q['codaNUM2018'];tgt=typ=='1+1+3' and len(times)==5
   if typ=='1+1+3' and not tgt:continue
   if tgt:allf[sec].append((t,idx))
   stats['all-confirmed-other']+=1
   if not(10<t<min((len(depth)-1)/10,duration*60)-30) or end-t>1.6 or not wet[round(t*10)]:continue
   pri=ang(t,-6,-2);level=float(depth[round((t-2)*10)]);rate=(level-depth[round((t-8)*10)])/6
   if not np.isfinite([pri,level,rate]).all():continue
   stats['guards-target' if tgt else 'guards-control']+=1
   if pri>10:continue
   items.append(dict(sec=sec,role=role,t=t,idx=idx,target=tgt,kind=typ,seg=int(segments[round(t*10)]),level=level,rate=rate,pre=pri))
  conditions={}
  for cutoff in (2,6):
   good=[r for r in items if not any(i!=r['idx'] and abs(r['t']-u)<=cutoff for u,i in allf[r['sec']])];cases=[i for i in good if i['target']];controls=[i for i in good if not i['target']];edges=[]
   for a,b in itertools.product(cases,controls):
    if (a['sec'],a['role'],a['seg'])!=(b['sec'],b['role'],b['seg']):continue
    dt=abs(a['t']-b['t']);x,y,z=abs(a['level']-b['level'])/8,abs(a['rate']-b['rate'])/.25,abs(a['pre']-b['pre'])/10
    if 16<=dt<=180 and a['rate']*b['rate']>0 and max(x,y,z)<=1:edges.append((x+y+z,dt,a['t'],b['t'],a['idx'],b['idx']))
   picked=[];used=[]
   for e in sorted(edges):
    if not any(abs(u-v)<16 for u,v in itertools.product(e[2:4],used)):picked.append(e);used.extend(e[2:4])
   res=[]
   for _,_,time,cclock,case,control in picked:
    a,b=outcome(time),outcome(cclock);res.append(dict(cue=case,control=control,times=[time,cclock],main=[a,b],sensitivity=[[outcome(t,f,m)for f in(-2,-1,0,1,2)for m in('mean','medoid')]for t in (time,cclock)]))
   conditions[cutoff]=dict(cues=len(cases),controls=len(controls),edges=len(edges),pairs=res)
  out.append(dict(day=day,tag=tag,name=name,guards=dict(stats),conditions=conditions))
 return out

def get_inputs(root,fetch):
 manifest = ROOT/'experiments/lead-runs/motion.tsv'
 with manifest.open() as f: files={r[0]:(r[1],r[-1]) for r in csv.reader(f,delimiter='\t')}
 for day,tag,_,_ in DUTY:
  filename='sw'+day[2:4]+'_'+tag+'prh10.mat'; pin,url=files[filename];rel='S06/'+filename
  try:retrieve(root,{rel:(pin,url.replace('data.mendeley.com','elsevier.digitalcommonsdata.com'))},fetch)
  except OSError:
   if not fetch:raise
   retrieve(root,{rel:(pin,url)},fetch)
 return manifest

def fork_context(root):
 """Show all nearby original rows, including wearer's, not just two selected external marked pulses."""
 raw=read(root/'S01/sperm-whale-dialogues.csv'); ann=read(root/'S19A/retag.csv'); source={}
 for r in raw:
  if r['REC'].startswith('sw085a'):source.setdefault(signature(r),[]).append(r)
 ret={r['codaNUM2018']:r for r in ann if r['Tag']=='sw085a'}
 pp=loadmat(root/'S06/sw15_085aprh10.mat',variable_names=['p','fs'],squeeze_me=True);assert pp['fs']==10;z=pp['p']
 for num in ['6778','6781']:
  named=ret[num];base=source[signature(named)];assert len(base)==1;rec=base[0]['REC'];t=float(named['TsTo']);Q=[]
  for k,q in ret.items():
   x=source.get(signature(q),[])
   if len(x)!=1 or x[0]['REC']!=rec:continue
   st=float(x[0]['TsTo']);en=float(signature(x[0])[1][-1]);
   if st<t+7 and en>t-7:Q.append((round(st-t,4),k,q['Focal'],q['guy_coda_type']))
  print('Fork external series',num,'pressure -12/0/+12 s (m):',[round(float(z[round((t+v)*10)]),2)for v in (-12,0,12)],'surrounding marks:',sorted(Q))

if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('data',type=Path);p.add_argument('--fetch',action='store_true');p.add_argument('--detail',action='store_true');args=p.parse_args()
 m=get_inputs(args.data,args.fetch);r=run(args.data,m)
 for cutoff in (2,6):
  groups=[x['conditions'][cutoff] for x in r]; rp=[(x['day'],x['name'],p)for x,g in zip(r,groups)for p in g['pairs']]; valid=[(d,n,v)for d,n,v in rp if all('error'not in m for m in v['main'])];
  print('isolation',cutoff,'s; qualifying case/control times:',sum(x['cues']for x in groups),sum(x['controls']for x in groups),'non-overlapping pairs:',len(rp),'readable pairs:',len(valid),'dates:',len(set(d for d,n,v in valid)),'individuals:',sorted(set(n for d,n,v in valid)))
  for d,n,v in valid:print(d,n,v['cue'],v['control'],'pre → post orientation change in degrees:',[(o['pre'],o['post'])for o in v['main']])
  if args.detail:
   for x,g in zip(r,groups): print('date denominator:',x['day'],x['name'],g['cues'],g['controls'],g['edges'],len(g['pairs']));
  print('of the fixed selected pairs, both pre arcs also <=10 degrees:',sum(all(m['prearc']<=10 for m in v['main'])for d,n,v in valid),'; no re-matching')
  print('new >=25-degree turns:',[sum(v['main'][i]['turn'] is True for d,n,v in valid)for i in (0,1)])
 fork_context(args.data)
