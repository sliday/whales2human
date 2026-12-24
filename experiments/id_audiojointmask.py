"""Chronological two-name omission with observed-versus-nominal joint tests."""
from collections import defaultdict
import csv
from itertools import combinations, product
from pathlib import Path
from statistics import mean
import sys
import numpy as np
from sklearn.preprocessing import StandardScaler

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import id_blockreject as br


def write(key,rows):
    with (here/f'id-audiojointmask-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


features,x = br.inputs(Path(sys.argv[1]))
meta = br.read(here/'id-audioindependence-components.csv',
               '9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')
assert all(r['clip']==v['clip'] for r,v in zip(meta,features,strict=True))
day = np.array([r['day'] for r in meta])
label = np.array([r['label'] for r in meta])
block = np.array([r['component'] for r in meta])
names = sorted(set(label))
dates = br.dates[1:]
folds,scores = [],[]
for removed in ['none']+names:
    for d in dates:
        past = (day<d)&(label!=removed)
        test = np.flatnonzero((day==d)&(label!=removed))
        for mask in combinations(sorted(set(label[past])),2):
            hidden = np.isin(label,mask)
            for arm,method in product(('raw','purge'),('full','profile')):
                train = past&~hidden
                if arm=='purge':
                    train &= ~np.isin(block,block[past&hidden])
                classes = sorted(set(label[train]))
                status = dict(removed=removed,day=d,mask=' '.join(mask),arm=arm,method=method,
                              train=int(train.sum()),classes=' '.join(classes),candidates=len(classes))
                batch = []
                if len(classes)>=2 and len(test):
                    assert max(day[train])<d and not set(classes)&set(mask)
                    data = x if method=='full' else x[:,10:]
                    w,p = br.classify(data,label,train,test)
                    scaled = StandardScaler().fit(data[train]).transform(data)
                    for i,pred,prob in zip(test,w,p):
                        gallery = np.flatnonzero(train&(label==pred))
                        dist = np.linalg.norm(scaled[gallery]-scaled[i],axis=1)
                        r = dict(status,clip=meta[i]['clip'],name=label[i],winner=pred,
                                 known=int(label[i] in classes),hidden=int(hidden[i]),correct=int(pred==label[i]),
                                 prob=float(prob),near=-float(min(dist)),nearest=meta[gallery[dist.argmin()]]['clip'])
                        scores.append(r)
                        batch.append(r)
                for skip in ['none']+names if removed=='none' else ['none']:
                    targets = [i for i in test if label[i]!=skip]
                    sub = [r for r in batch if r['name']!=skip and (r['known'] or r['hidden'])]
                    n_hidden = len(set(label[targets])&set(mask))
                    known = sum(r['known'] for r in sub)
                    for target in ('known','correct'):
                        a = [r for r in sub if r[target]]
                        b = [r for r in sub if not r[target]]
                        row = dict(status,skip=skip,target=target,queries=len(targets),tested=n_hidden,
                                   missing=sum(hidden[targets]),known=known,other=len(targets)-len(sub),
                                   positive=len(a),negative=len(b),pairs=len(a)*len(b))
                        for k in ('prob','near'):
                            row[k] = mean((u[k]>v[k])+.5*(u[k]==v[k]) for u,v in product(a,b)) if a and b else ''
                        folds.append(row)
write('predictions',scores)
write('folds',folds)

summary = []
cuts = [('all','none')]+[(cut,d) for cut in ('day','omit') for d in dates]
cuts += [(cut,k) for cut in ('refit','skip') for k in names]
for target,arm,method,scope in product(('known','correct'),('raw','purge'),('full','profile'),('both','fixed','one')):
    cells = [f for f in folds if f['target']==target and f['arm']==arm and f['method']==method
             and f['tested']==(1 if scope=='one' else 2) and (scope!='fixed' or f['mask']=='5560 5561')]
    for cut,val in cuts:
        sel = [f for f in cells if f['removed']==(val if cut=='refit' else 'none')
               and f['skip']==(val if cut=='skip' else 'none') and (cut!='day' or f['day']==val)
               and (cut!='omit' or f['day']!=val)]
        usable = [f for f in sel if f['pairs'] and f['known'] and f['missing']]
        daily = defaultdict(list)
        for f in usable:
            daily[f['day']].append(f)
        row = dict(target=target,arm=arm,method=method,scope=scope,cut=cut,value=val,
                   considered=len(sel),few_candidates=sum(f['candidates']<2 for f in sel),
                   days=len(daily),masks=len(usable),pairs=sum(f['pairs'] for f in usable))
        for k in ('prob','near'):
            row[k] = mean(mean(f[k] for f in g) for g in daily.values()) if daily else ''
        row['difference'] = row['near']-row['prob'] if daily else ''
        summary.append(row)
write('summary',summary)
