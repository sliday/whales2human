"""Structural ranges across feasible minimum clip abstentions."""
import csv
from collections import defaultdict
from itertools import product,combinations
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np

here=Path(__file__).resolve().parent
clock,sets,edges,runoff=map(Path,sys.argv[1:])


def read(path,key):
    if sha256(path.read_bytes()).hexdigest()!=key:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def write(key,records):
    with (here/f'id-pcmroster-{key}.csv').open('w') as f:
        out=csv.DictWriter(f,fieldnames=list(records[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(records)


rows=read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')
label={int(r['clip']):r['label'] for r in rows}
day={int(r['clip']):r['day'] for r in rows}
block={i:i for i in label}
for r in read(edges,'2a9a0c14138c52f5b766816dad8da01102d04c45bfc88bea74ec0f5bfbd84aae'):
    a,b=block[int(r['a'])],block[int(r['b'])]
    block={k:min(a,b) if v in (a,b) else v for k,v in block.items()}
assert all(len({day[i] for i in block if block[i]==b})==1 for b in set(block.values()))
queries=set()
for r in read(runoff,'d7a42fa3acda17d6bb94c976885cb2fb005925cf87b3cc3b47866630e8abd775'):
    if r['clean']=='0':
        i=int(r['clip'])
        assert (day[i],label[i],block[i])==(r['date'],r['actual'],int(r['block']))
        queries.add(i)
assert len(queries)==144
groups=defaultdict(set)
offset={}
options=defaultdict(list)
for r in read(clock,'5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69'):
    i=int(r['clip'])
    groups[int(r['component'])].add(i)
    offset[i]=int(r['offset'])
for r in read(sets,'b549866f27807613b126f7af78eb258afbb83232ff4ac841ba0be1724c1f34da'):
    i=int(r['clip'])
    options[i].append({offset[i]+v for v in map(int,r['samples'].split('|'))})
assert options.keys()==label.keys()
deletions=[]
for group in groups.values():
    ids=sorted(group)
    for k in range(len(ids)+1):
        possible=[]
        for drop in combinations(ids,k):
            kept=[i for i in ids if i not in drop]
            pairs=[(u,v) for u,v in combinations(range(len(kept)),2) if label[kept[u]]!=label[kept[v]]]
            if any(all(not sol[u]&sol[v] for u,v in pairs) for sol in product(*(options[i] for i in kept))):
                possible.append(drop)
        if possible:
            if k:
                deletions.append(possible)
            break
rosters=[set()]+[set().union(*v) for v in product(*deletions)]
assert len(set(map(frozenset,rosters)))==len(rosters)==8193
assert all(len(r)==13 for r in rosters[1:])
live={i:np.array([i not in r for r in rosters],dtype=int) for i in label}
days=sorted(set(day.values()))
names=sorted(set(label.values()))
query_days=sorted({day[i] for i in queries})
zero=np.zeros(len(rosters),dtype=int)


def measure(ids):
    entries=defaultdict(list)
    for i in ids:
        entries[block[i]].append(live[i])
    by_day=defaultdict(list)
    for b,values in entries.items():
        by_day[day[b]].append(np.maximum.reduce(values))
    counts=[sum(v) for v in by_day.values()]
    n=sum((v>0 for v in counts),zero)
    return dict(clips=sum((live[i] for i in ids),zero),blocks=sum(counts,zero),days=n,
                worst=n-(sum((v==1 for v in counts),zero)>0))


def bounds(**metrics):
    return {f'{k}_{t}':int(v) for k,x in metrics.items()
            for t,v in zip(('base','min','max'),(x[0],x[1:].min(),x[1:].max()))}


cells=[]
totals={}
for name in names:
    for d in ['all',*days]:
        ids=[i for i in label if label[i]==name and (d=='all' or day[i]==d)]
        if not ids:
            continue
        data=measure(ids)
        if d=='all':
            totals[name]=data['clips']
        cells.append(dict(name=name,date=d,**bounds(**data)))
write('cells',cells)
write('imbalance',[dict(a=a,b=b,**bounds(difference=totals[a]-totals[b])) for a,b in combinations(names,2)])
print('cells lost',[(r['name'],r['date']) for r in cells if r['clips_min']==0])
history=[]
stats={}
for name in names:
    for d in query_days:
        ids=[i for i in label if day[i]<d and label[i]==name]
        h=measure(ids)
        history.append(dict(name=name,date=d,**bounds(**h)))
        if name=='5703' and d=='2005-02-18':
            print('5703 Feb18',bounds(**h))
            print('without 161',bounds(**measure([i for i in ids if block[i]!=161])))
        for i in queries:
            if day[i]==d and label[i]==name:
                stats[i]=dict(n=zero+1,new=h['days']==0,known=h['days']>0,two=h['days']>=2,robust=h['worst']>=2)
write('history',history)
out=[]
for kind,keys in [('all',['all']),('name',names),('day',query_days)]:
    for key in keys:
        for keep in (0,1):
            ids=[i for i in queries if key in (day[i],label[i],'all')]
            result={k:sum((stats[i][k]*(live[i] if keep else 1) for i in ids),zero) for k in stats[min(ids)]}
            out.append(dict(kind=kind,key=key,drop_queries=keep,**bounds(**result)))
            if kind=='all' and not keep:
                assert result['known'][0]==132 and result['robust'][0]==77
write('queries',out)
for key in ('new','known','two','robust'):
    print('queries changing',key,sorted(i for i in queries if np.any(stats[i][key]!=stats[i][key][0])))
