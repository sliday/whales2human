"""Enumerate whole-component assignments and verify by vertex covers."""
import csv
from collections import Counter,defaultdict
from hashlib import sha256
from itertools import product,combinations
from math import prod
from pathlib import Path
import sys

here=Path(__file__).resolve().parent
clock,sets=map(Path,sys.argv[1:])


def rows(path,key=None):
    if key and sha256(path.read_bytes()).hexdigest()!=key:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def write(key,records):
    with (here/f'id-pcmexclusive-{key}.csv').open('w') as f:
        out=csv.DictWriter(f,fieldnames=list(records[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(records)


labels={int(r['clip']):(r['label'],r['day']) for r in rows(here/'id-pooledlag-features.csv')}
blocks=defaultdict(set)
offset={}
marks=defaultdict(set)
variants=defaultdict(list)
for r in rows(clock,'5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69'):
    i=int(r['clip'])
    blocks[int(r['component'])].add(i)
    assert offset.setdefault(i,int(r['offset']))==int(r['offset'])
    marks[i].add(int(r['local']))
for r in rows(sets,'b549866f27807613b126f7af78eb258afbb83232ff4ac841ba0be1724c1f34da'):
    i=int(r['clip'])
    x=set(map(int,r['samples'].split('|')))
    assert (x==marks[i])==bool(int(r['chosen']))
    variants[i].append(x)
assert len(labels)==231 and labels.keys()==variants.keys()==marks.keys()
for i in labels:
    variants[i].sort(key=lambda s:s!=marks[i])
    assert variants[i][0]==marks[i]
    variants[i]=[{offset[i]+v for v in x} for x in variants[i]]

def cover_options(edges,n):
    for k in range(n+1):
        possible={s for s in combinations(range(n),k)
                  if all(i in s or j in s for i,j in edges)}
        if possible:
            return possible


summary=[]
clips=[]
for block,group in sorted(blocks.items()):
    ids=sorted(group)
    n=len(ids)
    assert len({labels[i][1] for i in ids})==1
    for mode in ('fixed','tied'):
        choices=[range(1 if mode=='fixed' else len(variants[i])) for i in ids]
        counts=[]
        times=[]
        covers=set()
        implicated=set()
        for sol in product(*choices):
            edges={}
            for i,j in combinations(range(n),2):
                a,b=ids[i],ids[j]
                if labels[a][0]!=labels[b][0]:
                    shared=variants[a][sol[i]]&variants[b][sol[j]]
                    if shared:
                        edges[i,j]=shared
                        implicated.update([i,j])
            counts.append(sum(map(len,edges.values())))
            times.append(len(set().union(*edges.values())))
            covers.update(cover_options(edges,n))
        best=min(map(len,covers))
        covers={s for s in covers if len(s)==best}
        feasible=[]
        for sol in product(*[[-1,*c] for c in choices]):
            seen={}
            conflict=False
            for i,s in zip(ids,sol):
                if s<0:
                    continue
                for t in variants[i][s]:
                    if seen.setdefault(t,labels[i][0])!=labels[i][0]:
                        conflict=True
            if not conflict:
                feasible.append(sol)
        assert min(s.count(-1) for s in feasible)==best
        opt=[s for s in feasible if s.count(-1)==best]
        assert {tuple(j for j,v in enumerate(s) if v<0) for s in opt}==covers
        summary.append(dict(block=block,day=labels[ids[0]][1],mode=mode,n=n,
                            implicated=len(implicated),min_pairs=min(counts),
                            min_times=min(times),minimizers=counts.count(min(counts)),
                            drops=best,subsets=len(covers),solutions=len(opt)))
        for j,i in enumerate(ids):
            retained={s[j] for s in opt if s[j]>=0}
            can_drop=any(j in s for s in covers)
            status='forced_drop' if not retained else 'optional_drop' if can_drop else 'kept'
            clips.append(dict(block=block,clip=i,day=labels[i][1],label=labels[i][0],mode=mode,
                              implicated=int(j in implicated),status=status,sets=len(choices[j]),
                              retained=len(retained),default_possible=int(0 in retained)))
write('blocks',summary)
write('clips',clips)
for mode in ('fixed','tied'):
    rec=[r for r in summary if r['mode']==mode]
    for part in ('affected','unaffected'):
        sub=[r for r in rec if bool(r['implicated'])==(part=='affected')]
        print(mode,part,len(sub),{k:sum(r[k] for r in sub) for k in ['n','implicated','min_pairs','min_times','drops']})
        for k in ['minimizers','subsets','solutions']:
            print(k,'unique blocks',sum(r[k]==1 for r in sub),'product',prod(r[k] for r in sub))
    print('drops by day',Counter({d:sum(r['drops'] for r in rec if r['day']==d) for d in sorted({r['day'] for r in rec})}))
    for status in ('forced_drop','optional_drop','kept'):
        c=[r for r in clips if r['mode']==mode and r['status']==status and r['implicated']]
        print(status,len(c),Counter(r['label'] for r in c),'one timing if retained',sum(r['retained']==1 for r in c))
    assert sum(r['min_pairs'] for r in rec)==(19 if mode=='fixed' else 14)
