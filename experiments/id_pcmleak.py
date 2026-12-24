"""Chronological component membership under exact-run thresholds."""
from collections import defaultdict, Counter
import csv
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import sys

here=Path(__file__).resolve().parent
root,runs,schedule=map(Path,sys.argv[1:])


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-pcmleak-{key}.csv').open('w') as f:
        out=csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def cluster(vertices,links):
    groups={i:i for i in vertices}
    for i,j in sorted(links):
        a,b=sorted((groups[i],groups[j]))
        if a!=b:
            groups={i:a if v==b else v for i,v in groups.items()}
    return groups


def groups(graph,subset):
    cells=defaultdict(set)
    for i in sorted(subset):
        cells[graph[i]].add(i)
    return list(cells.values())


def pairs(graph,subset):
    return {k for g in groups(graph,subset) for k in combinations(sorted(g),2)}


def purge(graph,history,name):
    bad={graph[i] for i in history if labels[i]==name}
    return {i for i in history if graph[i] not in bad}


def clips(items):
    return ' '.join(map(str,sorted(items)))


L={int(r['clip']):r for r in read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')}
labels={i:r['label'] for i,r in L.items()}
days={i:r['day'] for i,r in L.items()}
edges={(int(r['a']),int(r['b'])) for r in read(root/'id-pcmfolds-edges.csv','2a9a0c14138c52f5b766816dad8da01102d04c45bfc88bea74ec0f5bfbd84aae')}
clock={int(r['clip']):int(r['component']) for r in read(root/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')}
length={(int(r['a']),int(r['b'])):int(r['frames']) for r in read(runs,'a86041beb48b2aea5b5474625d0c95dfea2feb466c5e809904eb95afedb25178')}
folds=defaultdict(list)
for r in read(schedule,'105fc4e594842144f0b58c7ae23d0625a8ad4fc501deb0ab0f6279a58ce0059d'):
    i=int(r['clip'])
    assert days[i]==r['date'] and labels[i]==r['actual']
    folds[r['date'],r['omit']].append(i)
old=cluster(L,edges)
original=pairs(old,L)
assert len(groups(old,L))==172 and len(folds)==20
assert sum(len(v) for (d,o),v in folds.items() if o=='none')==144 and sum(map(len,folds.values()))==449
all_files=set(range(1,363))
outside=all_files-L.keys()
assert len(outside)==131 and set(clock)==set(L)
fixed={1102,2205,4096}
summary,details,changes,bridges=[],[],[],[]
for threshold in sorted(fixed|set(length.values())):
    links={p for p,v in length.items() if v>=threshold}
    if threshold==1102:
        assert edges<=links
    sub=cluster(L,[p for p in links if set(p)<=L.keys()])
    full=cluster(all_files,links)
    direct=pairs(sub,L)
    ext=pairs(full,L)
    for i,j in sorted(ext-direct):
        bridges.append(dict(threshold=threshold,a=i,b=j,day=days[i],external=clips(k for k in outside if full[k]==full[i]),
                            originally_linked=int((i,j) in original)))
    if threshold==2205:
        print('clock partition difference',len(ext^pairs(clock,L)))
    external={full[i] for i in outside}
    cells=groups(full,L)
    changes_at=Counter()
    for (date,omit),q in sorted(folds.items()):
        test=set(q)
        assert test=={i for i in L if days[i]==date}
        history={i for i in L if days[i]<date}
        base=purge(old,history,omit)
        proj=purge(full,history,omit)
        within=purge(sub,history,omit)
        united={full[i] for i in test}&{full[i] for i in base}
        new_pair=pairs(full,base)-pairs(old,base)
        split_pair=pairs(old,base)-pairs(full,base)
        alt=dict(history=len(history),original=len(base),projected=len(proj),
                 train_overlap=sum(full[i] in united for i in base),
                 query_overlap=sum(full[i] in united for i in test),
                 excluded_link=len(base-proj),reinstated=len(proj-base),bridge_purge=len(within-proj),
                 joined_train_pairs=len(new_pair),split_train_pairs=len(split_pair))
        changes_at.update(alt)
        if threshold in fixed:
            details.append(dict(threshold=threshold,date=date,omit=omit,n=len(q),**alt,
                                newly_excluded=clips(base-proj),newly_included=clips(proj-base)))
    summary.append(dict(threshold=threshold,links=len(links),before=len(groups(sub,L)),after=len(cells),
                        bridged=len(ext-direct),added=len(ext-original),split=len(original-ext),
                        mixed_dates=sum(len({days[i] for i in c})>1 for c in cells),
                        linked_labels=sum(full[i] in external for i in L),
                        linked_extras=sum(full[i] in {full[k] for k in L} for i in outside),
                        **changes_at))
    if threshold in fixed:
        for i,j in sorted((original^ext)|(ext-direct)):
            changes.append(dict(threshold=threshold,a=i,b=j,day_a=days[i],day_b=days[j],
                                prior=int((i,j) in original),restricted=int((i,j) in direct),
                                projected=int((i,j) in ext)))
write('summary',summary)
write('folds',details)
write('changes',changes)
print(*summary[0])
for row in summary:
    if row['threshold'] in fixed:
        print(*row.values())
print('thresholds',len(summary))
for key in ('bridged','added','mixed_dates','train_overlap','query_overlap','excluded_link','bridge_purge','joined_train_pairs'):
    print(key,'maximum across thresholds',max(r[key] for r in summary))
write('bridges',bridges)
