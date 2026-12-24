"""Search ordered labels and anonymous partitions together."""
from collections import defaultdict
from hashlib import sha256
from itertools import permutations, combinations
from pathlib import Path
import csv
import sys
import wave
import numpy as np

here = Path(__file__).parent
root,folder,blind_path,joint_path = map(Path,sys.argv[1:])


def read(name,digest):
    path = folder/f'id-{name}.csv'
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-namefree-{key}.csv').open('w') as f:
        w = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def key(r):
    return r['component'],r['second']


queries = read('nameref-decisions','963dc7fd02467c636059507b8857ab71ee39ebb05ba58a36a381142fe4063f96')
chain = {key(r):r for r in read('namechain-decisions','b450d112eb5aba435a7f08fffe717db222d12fd5534cd2fe92973d66f648ec64')}
marks = defaultdict(list)
for r in read('namechain-marks','d96d9af99bf617154809636403115addf5c22988efcc9ec13e5b03c745ea8964'):
    marks[key(r)].append(r)

audio = {}
digest = sha256()
used = {m['clip'] for group in marks.values() for m in group}
for i in range(1,363):
    path = root/'S07'/f'{i}.wav'
    digest.update(sha256(path.read_bytes()).digest())
    if str(i) in used:
        with wave.open(str(path)) as f:
            audio[str(i)] = np.frombuffer(f.readframes(f.getnframes()),'<i2').astype(float)
if digest.hexdigest()!='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3':
    raise ValueError('S07 release mismatch')


def feature(x):
    v = x-x.mean()
    c = np.correlate(v,v,'full')[440:]
    assert len(v)==441 and c[0]>0
    return abs(c[89:221])/c[0],np.sqrt(np.mean(v*v))


def lag(x,y):
    return int(np.argmax(x[0]+y[0]))+89


def checked(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


blind = {(key(r),r['mode']):r for r in checked(blind_path,
         '1bb95bc8f5856691c3fe8ee0a6621b3d9c204f58bbff03611fcb24f083acd8d5')}
joint = {(key(r),r['position'],r['method']):r for r in checked(joint_path,
         '7aeb0ee58fcbb8a2bb42d1b08ad8565d54cd07952d5a240bbee4926c8ef1ab7f')}


def solve(cuts,refs,group):
    if group=='level':
        order = sorted(range(4),key=lambda j:-cuts[j][1])
        if cuts[order[1]][1]==cuts[order[2]][1]:
            return {}
        pairs = [order[:2]]
    elif group=='given':
        pairs = [(0,1)]
    else:
        pairs = [(0,i) for i in range(1,4)]
    costs = {}
    for pair in pairs:
        comp = sorted(set(range(4))-set(pair))
        p,q = lag(*(cuts[i] for i in pair)),lag(*(cuts[i] for i in comp))
        for a,b in permutations(sorted(refs),2):
            assignment = tuple(a if i in pair else b for i in range(4))
            costs[assignment] = abs(p-refs[a])+abs(q-refs[b])
    return costs


def replay():
    for q in queries:
        truth = tuple([q['first']]*2+[next(n for n in q['names'].split() if n!=q['first'])]*2)
        c = chain[key(q)]
        for position in ['anchor','center']:
            if position=='center' and c['complete']=='0':
                continue
            cuts = []
            for x in marks[key(q)]:
                t = int(x[position])
                cuts.append(feature(audio[x['clip']][t-88:t+353]))
            for mode in ['intact','first','second','both']:
                baseline = blind[key(q),mode]
                med = {n:float(v) for n,v in (s.split('/') for s in baseline['medians'].split())}
                assert len(med)==5-int(mode!='intact')-int(mode=='both')
                for group,labels in [('given','given'),('given','all'),('joint','given'),
                                     ('level','given'),('joint','all'),('level','all')]:
                    if mode!='intact' and labels=='given':
                        continue
                    refs = med if labels=='all' else {n:med[n] for n in set(truth)}
                    costs = solve(cuts,refs,group)
                    if group!='given':
                        for perm in permutations(range(4)):
                            alt = solve([cuts[i] for i in perm],refs,group)
                            assert {tuple(a[i] for i in perm):v for a,v in costs.items()}==alt
                    best = [a for a,v in costs.items() if v==min(costs.values())]
                    splits = {tuple(i for i in range(4) if a[i]==a[0]) for a in best}
                    partition = splits=={(0,1)}
                    issued = len(best)==1
                    exact = issued and best[0]==truth
                    same_names = issued and set(best[0])==set(truth)
                    if group=='given' and labels=='all' and position=='anchor':
                        assert issued==bool(int(baseline['issued'])) and exact==bool(int(baseline['exact']))
                    if group!='given' and labels=='given':
                        ref = joint[key(q),position,group]
                        assert [issued,exact,partition]==[bool(int(ref[x])) for x in ['issued','exact','partition']]
                    if group=='given' and labels=='given':
                        old = float(c['initial' if position=='anchor' else 'moved'])
                        assert issued==(old!=.5) and exact==(old==1)
                    yield dict(component=q['component'],second=q['second'],day=q['day'],names=q['names'],
                               complete=int(c['complete']),position=position,mode=mode,group=group,labels=labels,
                               cost=min(costs.values(),default=''),options=len(costs),ties=len(best),
                               assignment=' '.join(best[0]) if issued else '',partition=int(partition),
                               partition_tie=int(len(splits)!=1),wrong_partition=int(len(splits)==1 and not partition),
                               issued=int(issued),exact=int(exact),false=int(issued and not exact),
                               wrong_split=int(issued and not partition),wrong_labels_only=int(issued and partition and not exact),
                               wrong_name_set=int(issued and not same_names),refused=int(not issued))


def summarize(rows):
    for sample in ['original','shared','shifted']:
        for mask in ['intact','first','second','single','both']:
            data = [r for r in rows if (r['position']=='center')==(sample=='shifted')
                    and (sample=='original' or r['complete'])
                    and (r['mode']==mask or (mask=='single' and r['mode'] in ['first','second']))]
            for group,labels in sorted({(r['group'],r['labels']) for r in data}):
                block = [r for r in data if r['group']==group and r['labels']==labels]
                subsets = [('all','',block)]
                for attr in ['day','names']:
                    for k in sorted({r[attr] for r in block}):
                        subsets.append((attr,k,[r for r in block if r[attr]==k]))
                        if attr=='day':
                            subsets.append(('drop_day',k,[r for r in block if r[attr]!=k]))
                for scope,k,sub in subsets:
                    yield dict(sample=sample,mode=mask,group=group,labels=labels,scope=scope,key=k,n=len(sub),
                               components=len({r['component'] for r in sub}),
                               **{field:sum(r[field] for r in sub) for field in list(rows[0])[13:]})


rows = list(replay())
assert len(rows)==450
write('decisions',rows)
write('summary',list(summarize(rows)))
