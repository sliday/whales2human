from __future__ import annotations
import argparse
import csv,hashlib,json
from collections import defaultdict
from decimal import Decimal,ROUND_HALF_EVEN
from itertools import combinations
from pathlib import Path
import numpy as np

R='17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
S='1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
TAGS={f'sw{x}' for x in ('106a','114b','119a','061b','078a','085a','090a','091a','097a','100b','103a','115b','133a','134a')}
MODES=('drop_join','barrier','retain_other','whole_block_drop')

def sha(p):
 h=hashlib.sha256(); f=open(p,'rb')
 while True:
  b=f.read(1<<20)
  if not b: break
  h.update(b)
 f.close(); return h.hexdigest()

def classify(g):
 if len(g)<2 or len(g)>40 or not all(x.is_finite() and x>0 for x in g): return None
 q=(g[-1]*(len(g)-1)/sum(g[:-1])).quantize(Decimal('0.000000001'),rounding=ROUND_HALF_EVEN)
 return 0 if q<Decimal('.8') else (2 if q>Decimal('1.25') else 1)

def load(p,q):
 assert sha(p)==R and sha(q)==S
 with p.open(encoding='utf-8-sig',newline='') as f: source=list(csv.DictReader(f))
 with q.open(encoding='utf-8-sig',newline='') as f: dialogue=list(csv.DictReader(f))
 encounters={}
 with (Path(__file__).resolve().parents[2]/'tools/encounters.csv').open(encoding='utf-8-sig',newline='') as f:
  for a in csv.DictReader(f):
   for view in a['views'].split():
    if view.startswith('S19A:'): encounters['sw'+view[5:]]=a['date']
 records=[]
 for i,a in enumerate(source,2):
  n=int(a['nClicks']); gaps=[Decimal(a[f'ICI{k}']) for k in range(1,n)] if n<=41 else []
  rec=a['REC']; subsection=''
  if rec=='sw061b00':
   matches={b['REC'][6:9] for b in dialogue if b['REC'].startswith('sw061b') and abs(Decimal(b['TsTo'])-Decimal(a['TsTo']))<=Decimal('.0001')}
   if len(matches)!=1: raise ValueError(f'no unique S01 subsection for S19A row {i}')
   subsection=next(iter(matches))
  records.append({'date':encounters[a['Tag']],'panel':'early' if encounters[a['Tag']]<'2015-04-01' else 'late',
   'tag':a['Tag'],'rec':rec,'part':subsection,'line':i,'time':Decimal(a['TsTo']),'raw':int(a['Whale']),
   'gaps':gaps,'class':classify(gaps)})
 return records

def barriers(records):
 by=defaultdict(list)
 for x in records:
  if x['raw'] in (1,2) and x['class'] is not None: by[(x['date'],len(x['gaps']))].append(x)
 blocked=set()
 for group in by.values():
  for left,right in combinations(group,2):
   if left['tag']!=right['tag'] and left['raw']==right['raw']==1 and all(abs(a-b)<Decimal('.002') for a,b in zip(left['gaps'],right['gaps'])):
    blocked.update((left['line'],right['line']))
 return blocked

def segments(records,blocked,kind):
 grouped=defaultdict(list)
 for x in records: grouped[(x['date'],x['tag'],x['rec'],x['part'])].append(x)
 mult={(x['tag'],x['rec']) for x in records if x['raw']>2}
 result=[]
 for key,items in sorted(grouped.items()):
  day,tag,rec,part=key
  if kind=='whole_block_drop' and (tag,rec) in mult: continue
  items.sort(key=lambda z:(z['time'],z['line'])); current=[]
  for x0 in items:
   x=dict(x0)
   if x['raw']>2 and kind in ('drop_join','barrier','whole_block_drop'):
    if kind=='barrier' and current: result.append((key,current)); current=[]
    continue
   x['role']=2 if kind=='retain_other' and x['raw']>1 else x['raw']
   if x['class'] is None or x['line'] in blocked:
    if current: result.append((key,current)); current=[]
    continue
   if current and not (Decimal(0)<x['time']-current[-1]['time']<=Decimal(10)):
    result.append((key,current)); current=[]
   current.append(x)
  if current: result.append((key,current))
 return result

def candidates(segments):
 out=[]; n=0
 for key,seq in segments:
  n+=max(0,len(seq)-2)
  for j in range(2,len(seq)):
   b,c,d=seq[j-2:j+1]
   if max(b['time']+sum(b['gaps']),c['time']+sum(c['gaps']))>d['time']-Decimal('.1'): continue
   order=100*b['role']+10*c['role']+d['role']
   if order in (121,211): out.append({'key':key,'seq':seq,'j':j,'order':order,
    'loc':(key[0],key[1],key[2],key[3],b['line'],c['line'],d['line'])})
 return out,n

def eval_score(rows,relabeled=None):
 data={121:[0,0,0],211:[0,0,0]}
 for x in rows:
  seq=x['seq']; j=x['j']
  if relabeled is None: b,c,d=(seq[j-2]['class'],seq[j-1]['class'],seq[j]['class'])
  else: b,c,d=(relabeled[(id(seq),j-2)],relabeled[(id(seq),j-1)],relabeled[(id(seq),j)])
  if b==c: continue
  v=data[x['order']];v[0]+=1
  same=d==b if x['order']==121 else d==c
  other=d==c if x['order']==121 else d==b
  if same:v[1]+=1
  elif other:v[2]+=1
 scores={k:(v[1]-v[2])/v[0] if v[0] else -1.0 for k,v in data.items()}
 return data,scores,min(scores.values())

def null(seg,rows,observed,include_inactive=False):
 rng=np.random.default_rng(1851); draws=[]
 active=set()
 for key,series in seg:
  for j in range(2,len(series)):
   b,c,d=series[j-2:j+1]
   if max(b['time']+sum(b['gaps']),c['time']+sum(c['gaps']))<=d['time']-Decimal('.1'):
    active.add(id(series)); break
 for _ in range(999):
  changed={}
  for key,series in seg:
   if not include_inactive and id(series) not in active: continue
   for role in sorted({x['role'] for x in series}):
    positions=[i for i,x in enumerate(series) if x['role']==role]
    vals=np.array([series[i]['class'] for i in positions],dtype=np.int8)
    vals=np.roll(vals,int(rng.integers(len(positions))))
    for ix,v in zip(positions,vals):changed[(id(series),ix)]=int(v)
  draws.append(eval_score(rows,changed)[2])
 z=np.asarray(draws)
 return {'below':int((z<observed).sum()),'equal':int((z==observed).sum()),'above':int((z>observed).sum()),
  'q025':float(np.quantile(z,.025)),'median':float(np.quantile(z,.5)),'q975':float(np.quantile(z,.975))}

def main(rpath,dpath,out,historical=None):
 all_rows=load(rpath,dpath)
 rows=[x for x in all_rows if x['tag'] in TAGS]
 blocked=barriers(rows if historical=='roster-only' else all_rows)
 nblocked_all=len(blocked)
 nblocked_roster=sum(x['line'] in blocked for x in rows)
 result={'input_hashes':{'roles':R,'dialogues':S},'disputed_wearer_rows_all_tags':nblocked_all,'disputed_wearer_rows_in_roster':nblocked_roster,'panels':{}}
 if historical:
  result['historical']=historical
 for panel in ('early','late'):
  po={}; saved={}
  for kind in MODES:
   seg=[(k,s) for k,s in segments(rows,blocked,kind) if any(x['panel']==panel for x in s)]
   cand,all_n=candidates(seg); valid,sc,prim=eval_score(cand); phase=null(seg,cand,prim,include_inactive=historical is not None)
   dayrows=defaultdict(lambda:{'121':[0,0,0],'211':[0,0,0]})
   for x in cand:
    ss=x['seq'];j=x['j'];b,c,d=ss[j-2]['class'],ss[j-1]['class'],ss[j]['class']
    if b==c:continue
    v=dayrows[x['key'][0]][str(x['order'])];v[0]+=1
    same=d==b if x['order']==121 else d==c; other=d==c if x['order']==121 else d==b
    if same:v[1]+=1
    elif other:v[2]+=1
   loo={}
   for day in sorted(dayrows):
    reduced=[x for x in cand if x['key'][0]!=day]
    loo[day]={str(order):value for order,value in eval_score(reduced)[1].items()}
   po[kind]={'streams':len(seg),'eligible_triples':len(cand),'all_consecutive_triples':all_n,
    'conflicts':{str(k):v for k,v in valid.items()},'scores':{str(k):v for k,v in sc.items()},'primary':prim,
    'phase':phase,'by_date':dict(dayrows),'leave_one_date_out':loo}
   saved[kind]=[(x['loc'],x['order'],tuple(s['class'] for s in x['seq'][x['j']-2:x['j']+1])) for x in cand if x['seq'][x['j']-2]['class']!=x['seq'][x['j']-1]['class']]
  po['changed_vs_drop_join']={}
  base={loc:(order,classes) for loc,order,classes in saved['drop_join']}
  for kind in MODES[1:]:
   cur={loc:(order,classes) for loc,order,classes in saved[kind]}; changed=sum(base.get(k)!=cur.get(k) for k in set(base)|set(cur))
   po['changed_vs_drop_join'][kind]={'n_changed':changed}
  result['panels'][panel]=po
 (out/'third-role-check.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
 primary=json.loads((out/'third-role-result.json').read_text(encoding='utf-8'))
 assert primary.get('historical')==historical
 assert primary['bad_wearer_rows_all_tags']==nblocked_all
 assert primary['bad_wearer_rows_in_roster']==nblocked_roster
 for p in result['panels']:
  for m in MODES:
   a=primary['panels'][p][m];b=result['panels'][p][m]
   for field in b:
    assert a[field]==b[field],(p,m,field,a[field],b[field])
   if m!='drop_join': assert primary['panels'][p]['changed_vs_drop_join'][m]['n_changed']==result['panels'][p]['changed_vs_drop_join'][m]['n_changed'],(p,m,'changes')
 print('Independent source reconstruction and scoring agree for both panels and all four treatments.')

if __name__=='__main__':
 parser=argparse.ArgumentParser(description='Independently check the four third-role stream treatments.')
 parser.add_argument('roles',type=Path)
 parser.add_argument('dialogues',type=Path)
 parser.add_argument('output',type=Path)
 parser.add_argument('--historical',choices=('roster-only','all-streams'),help='Check a superseded replay.')
 args=parser.parse_args()
 main(args.roles,args.dialogues,args.output,args.historical)
