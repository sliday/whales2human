"""Chronological score ranking with #2130 full, profile, timing and count inputs."""
from collections import defaultdict, Counter
from itertools import product
from pathlib import Path
from statistics import mean
import csv
import sys
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import id_blockreject as br

def write(label,rows):
    with (here/f'id-audioablate-{label}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)

features,x = br.inputs(Path(sys.argv[1]))
meta = br.read(Path(sys.argv[2]),'9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')
prior = br.read(Path(sys.argv[3]),'04d60280aab50bc36d3c10f6042f4db979360cd11f0d9f5daf319c968c6ffa8e')
check = {(r['arm'],r['omit'],r['clip']):r for r in prior if r['schedule']=='past' and r['common_fit']=='1'}
assert len(check)==542
assert all(r['clip']==v['clip'] for r,v in zip(meta,features,strict=True))
day = np.array([r['day'] for r in meta])
label = np.array([r['label'] for r in meta])
block = np.array([r['component'] for r in meta])
banks = {'full':x,'profile':x[:,10:],'timing':x[:,:10],'count':x[:,:1]}
arms = ('raw','purge')
out,folds = [],[]
for d in br.dates:
    test = np.flatnonzero(day==d)
    for omit in sorted(set(label[test])):
        hidden = (day<d)&(label==omit)
        masks = {}
        for arm in arms:
            mask = (day<d)&(label!=omit)
            if arm=='purge':
                mask &= ~np.isin(block,block[hidden])
            masks[arm] = mask
        assert set(label[masks['raw']])==set(label[masks['purge']])
        for arm,train in masks.items():
            for method,data in banks.items():
                status = dict(day=d,omit=omit,arm=arm,method=method,train=int(sum(train)),
                              hidden=int(sum(label[test]==omit)),known=int(sum(np.isin(label[test],label[train]))))
                batch = []
                if len(set(label[train]))>=2:
                    pred,scores = br.classify(data,label,train,test)
                    for i,p,s in zip(test,pred,scores):
                        ref = check[arm,omit,meta[i]['clip']]
                        role = 'hidden' if label[i]==omit else 'known'
                        assert ref['role']==role and (role=='hidden' or label[i] in label[train])
                        if method=='full':
                            assert ref['winner']==p and abs(float(ref['score'])-s)<1e-10
                            assert int(ref['original'])==int(s>=.90)
                        batch.append(dict(day=d,omit=omit,clip=meta[i]['clip'],label=label[i],n=int(x[i,0]),
                                          role=role,arm=arm,method=method,winner=p,score=float(s),
                                          issued=int(s>=.90),correct=int(p==label[i])))
                out.extend(batch)
                for equal in (False,True):
                    pairs = [(r['score'],v['score']) for r in batch if r['role']=='known'
                             for v in batch if v['role']=='hidden' and (not equal or v['n']==r['n'])]
                    k = 'matched' if equal else 'all'
                    status[k+'_pairs']=len(pairs)
                    status[k+'_ties']=sum(a==b for a,b in pairs)
                    status[k+'_rank']=mean((a>b)+.5*(a==b) for a,b in pairs) if pairs else ''
                folds.append(status)
write('folds',folds)
write('scores',out)
assert len(out)==4*len(check)
dates = sorted({v['day'] for v in out})
summary = []
for arm,method in product(arms,banks):
    sub = [v for v in out if v['method']==method and v['arm']==arm]
    profile = {(r['clip'],r['omit']):r for r in out if r['method']=='profile' and r['arm']==arm}
    for scope,val in [('all','all')]+[(a,d) for a in ('day','omit_day') for d in dates]:
        selected = [d for d in dates if scope=='all' or (d==val)==(scope=='day')]
        cells = [f for f in folds if f['arm']==arm and f['method']==method and f['day'] in selected]
        result = dict(arm=arm,method=method,scope=scope,value=val)
        for k in ('all','matched'):
            groups = defaultdict(list)
            for cell in cells:
                if cell[k+'_pairs']:
                    groups[cell['day']].append(cell[k+'_rank'])
            result[k+'_masks']=sum(map(len,groups.values()))
            result[k+'_days']=len(groups)
            result[k+'_rank']=mean(mean(v) for v in groups.values()) if groups else ''
        for role in ('known','hidden'):
            daily = defaultdict(Counter)
            for r in sub:
                if r['day'] not in selected or r['role']!=role:
                    continue
                prev = profile[r['clip'],r['omit']]
                a = r['issued']
                h = r['correct']
                daily[r['day']].update(n=1,forced=h,hit=a*h,wrong=a*(1-h),withheld=1-a,
                    gained=a*(1-prev['issued']),lost=(1-a)*prev['issued'],
                    switched=int(a and prev['issued'] and prev['winner']!=r['winner']))
            for key in ('n','forced','hit','wrong','withheld','gained','lost','switched'):
                result[role+'_'+key]=sum(v[key] for v in daily.values())
                if key in ('forced','hit','wrong'):
                    result[role+'_'+key+'_daily']=mean(v[key]/v['n'] for v in daily.values())
        summary.append(result)
write('summary',summary)
for arm in arms:
    for scope in ('day','omit_day'):
        for d in dates:
            entries = {v['method']:v for v in summary if v['arm']==arm and v['scope']==scope and v['value']==d}
            print(arm,scope,d,*[round(entries['full'][k]-entries['profile'][k],6)
                                if entries['full'][k]!='' else 'NA' for k in ('all_rank','matched_rank')])
