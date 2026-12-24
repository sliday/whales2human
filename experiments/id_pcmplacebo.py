"""Matched historical endpoint deletions adapted from markdrop a51f0cd6d."""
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
    with (here/f'id-pcmplacebo-{key}.csv').open('w') as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


audit = read(Path(sys.argv[3]),'100207dd8d47a009dc08f90d6cf31a5f609c89acf20f3b4ced44ad2e184c1295')
reference = read(Path(sys.argv[4]),'fbd89d8e947c25d5c426452838b8895784727fe7256fd6e9569881e9578cee84')
ref = {int(r['clip']):r for r in reference if r['omit']=='none' and r['arm']=='refit' and r['k']=='26'}
targets = {int(r['clip']) for r in audit if r['mode']=='tied' and r['status']=='optional_drop'}
keep = ~np.isin(clip,list(targets))
assert len(ref)==144 and keep.sum()==205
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
actual = model(keep)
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
for strategy,seed in [('cell',26341),('component',26342)]:
    rng = np.random.default_rng(seed)
    cells = defaultdict(list)
    for i,c in enumerate(clip):
        cells[day[i],y[i],mode[i] if strategy=='component' else 'all'].append(i)
    possible = 1
    for (d,a,b),ix in sorted(cells.items()):
        r = int(sum(~keep[ix]))
        choices = math.comb(len(ix),r)
        possible *= choices
        strata.append(dict(strategy=strategy,date=d,label=a,status=b,n=len(ix),remove=r,choices=choices,forced_overlap=max(0,2*r-len(ix))))
    samples = []
    pred = []
    for rep in range(199):
        selected = np.ones(len(clip),bool)
        for _,ix in sorted(cells.items()):
            selected[rng.choice(ix,int(sum(~keep[ix])),replace=False)] = False
        assert selected.sum()==205
        samples.append(selected)
        res = model(selected)
        pred.append(res)
        draws.append(dict(strategy=strategy,rep=rep,removed=' '.join(map(str,clip[~selected])),
                          overlap=int(sum(~selected & ~keep)),rerank=int(sum(res[:,1]==y[q])),components=len(set(block[selected]))))
    print(strategy,'possible, distinct, distinct by past',possible,len(set(map(bytes,samples))),
          [len({bytes(s[past]) for s in samples}) for past,_ in folds],flush=True)
    values = np.stack([old,actual]+pred)
    gate = values[:,:,3]
    bad = (gate!='') & (gate!=y[q]) & ~absent
    metrics = dict(enrolled_error=bad, newcomer_error=(gate!='')&absent,
                   hit=gate==y[q], rerank=values[:,:,1]==y[q])
    for row,i in zip(draws[-len(pred):],range(2,len(values))):
        row.update(errors=' '.join(map(str,clip[q[bad[i]]])),wrong=int(sum(bad[i])),
                   newcomer=int(sum(metrics['newcomer_error'][i])),hits=int(sum(metrics['hit'][i])))
    print(strategy,'both',sum(np.all(bad[2:,np.isin(clip[q],[213,219])],axis=1)))
    for label,sub in splits.items():
        for name,array in metrics.items():
            baseline,filtered,*samples_list = array[:,sub].sum(axis=1)
            z = np.array(samples_list)
            lo,med,hi = np.quantile(z,[.05,.5,.95])
            summary.append(dict(strategy=strategy,split=label,metric=name,n=sum(sub),
                                old=baseline,filtered=filtered,mean=z.mean(),minimum=z.min(),p05=lo,
                                median=med,p95=hi,maximum=z.max(),at_or_above=sum(z>=filtered),
                                histogram=' '.join(f'{v}={sum(z==v)}' for v in sorted(set(z)))))
            if label=='all':
                print(summary[-1],flush=True)
write('strata',strata)
write('draws',draws)
write('summary',summary)
