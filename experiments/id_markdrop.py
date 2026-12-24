"""Chronological deletion controls for markfit. Reuse reviewed #2221 fits."""
import csv
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import math
import sys
import numpy as np

here = Path(__file__).resolve().parent
release = Path(sys.argv[2]).resolve()
for name,sha in [('id_runoff','57b047c2389781c91b70cc13b838c18d3f871c9bf36bfcaa35963f5e7fcd9ee3'),
                 ('id_runoffmask','6106bf4ad2cc01156ae62bb31c7d47dbe335613ef1eb0ef1a7d036c6047acaa2')]:
    if sha256((release/(name+'.py')).read_bytes()).hexdigest()!=sha:
        raise ValueError(name)
sys.path.insert(0,str(release))
from id_runoffmask import clip,day,y,block,read,predict,direct,pos


def write(key,rows):
    with (here/f'id-markdrop-{key}.csv').open('w') as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


marks = read(Path(sys.argv[3]),'b549866f27807613b126f7af78eb258afbb83232ff4ac841ba0be1724c1f34da')
reference = read(Path(sys.argv[4]),'c4b8b0823bcb92008f5a4d774923873cc111911ac9cef873094564bed55bc6c8')
ref = {int(r['clip']):r for r in reference if r['omit']=='none'}
sets = defaultdict(set)
for row in marks:
    sets[int(row['clip'])].add(row['samples'])
unique = np.array([len(sets[c])==1 for c in clip])
assert len(ref)==144 and unique.sum()==167
mode = np.array(['singleton' if sum(block==b)==1 else 'pure' if len(set(y[block==b]))==1 else 'mixed' for b in block])
q = np.array([pos[c] for c in sorted(ref)])
dates = sorted(set(day[q]))
folds = [(day<d,np.flatnonzero(day[q]==d)) for d in dates]
rules = ['first','rerank','base','gate']


def model(mask):
    result = np.full((len(q),4),'',dtype='<U8')
    for past,ix in folds:
        train = past&mask
        ids = set(y[train])
        if len(ids)<2 or not any(len(set(day[train&(y==a)]))>=2 for a in ids):
            raise ValueError('unsupported history')
        assert ids==set(y[past])
        roster,scores = predict(train,q[ix])
        pairs = defaultdict(list)
        for k,r in zip(ix,scores):
            i,j = np.argsort(-r,kind='stable')[:2]
            assert r[i]>r[j]
            result[k,0]=roster[i]
            if r[i]>=.80:
                result[k,2]=roster[i]
            pairs[tuple(sorted((roster[i],roster[j])))].append(k)
        for pair,indices in pairs.items():
            p = direct(train&np.isin(y,pair),q[indices])
            for k,v in zip(indices,p):
                result[k,1]=pair[1] if v>.5 else pair[0] if v<.5 else result[k,0]
                if result[k,0]==result[k,1]:
                    result[k,3]=result[k,2]
    return result


old = model(np.ones(len(clip),bool))
actual = model(unique)
for start,pred in [('old_',old),('',actual)]:
    expect = [[ref[clip[i]][start+key] for key in rules] for i in q]
    np.testing.assert_array_equal(pred,expect)
absent = np.array([ref[clip[i]]['status']!='known' for i in q])
assert absent.sum()==12
print('natural old filtered', (old==y[q,None]).sum(axis=0),(actual==y[q,None]).sum(axis=0),flush=True)

splits = {'all':np.ones(len(q),bool)}
for name,values in [('date',day[q]),('IDN',y[q])]:
    for v in sorted(set(values)):
        splits[name+'='+v] = values==v
        if name=='date':
            splits['drop='+v]=values!=v
strata,draws,summary = [],[],[]
for strategy,seed in [('cell',23261),('component',23262)]:
    rng = np.random.default_rng(seed)
    cells = defaultdict(list)
    for i,c in enumerate(clip):
        cells[day[i],y[i],mode[i] if strategy=='component' else 'all'].append(i)
    possible = 1
    for (d,a,b),ix in sorted(cells.items()):
        r = int(sum(~unique[ix]))
        choices = math.comb(len(ix),r)
        possible *= choices
        strata.append(dict(strategy=strategy,date=d,label=a,status=b,n=len(ix),remove=r,choices=choices))
    samples = []
    pred = []
    for rep in range(199):
        selected = np.ones(len(clip),bool)
        for _,ix in sorted(cells.items()):
            selected[rng.choice(ix,int(sum(~unique[ix])),replace=False)] = False
        assert selected.sum()==167
        samples.append(selected)
        res = model(selected)
        pred.append(res)
        draws.append(dict(strategy=strategy,rep=rep,removed=' '.join(map(str,clip[~selected])),
                          rerank=int(sum(res[:,1]==y[q])),components=len(set(block[selected]))))
    print(strategy,'possible, distinct, distinct by past',possible,len(set(map(bytes,samples))),
          [len({bytes(s[past]) for s in samples}) for past,_ in folds],flush=True)
    values = np.stack([old,actual]+pred)
    metrics = dict(hit=values==y[q,None],issued=values!='',
                   wrong=(values!='')&(values!=y[q,None]),absent=(values!='')&absent[:,None])
    for label,sub in splits.items():
        for k,rule in enumerate(rules):
            for name,array in metrics.items():
                scores = array[:,sub,k].sum(axis=1)
                baseline,filtered = scores[:2]
                z = scores[2:]
                lo,med,hi = np.quantile(z,[.05,.5,.95])
                result = dict(strategy=strategy,split=label,rule=rule,metric=name,n=sum(sub),
                              old=baseline,filtered=filtered,mean=z.mean(),minimum=z.min(),p05=lo,
                              median=med,p95=hi,maximum=z.max(),at_or_below=sum(z<=filtered),
                              count_loss=baseline-z.mean(),extra_loss=z.mean()-filtered)
                summary.append(result)
                if label=='all' and name=='hit':
                    print(strategy,rule,baseline,filtered,round(z.mean(),2),z.min(),lo,med,hi,z.max(),sum(z<=filtered))
write('strata',strata)
write('draws',draws)
write('summary',summary)
