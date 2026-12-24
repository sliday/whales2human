"""Six-way supplied-name assignment on anonymous quartet cuts."""
from collections import defaultdict
from hashlib import sha256
from itertools import permutations, combinations
from pathlib import Path
import csv
import sys
import wave
import numpy as np

here = Path(__file__).parent
root,folder = map(Path,sys.argv[1:])


def read(name,digest):
    path = folder/f'id-{name}.csv'
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-namejoint-{key}.csv').open('w') as f:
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


def solve(cuts,refs,level):
    if level:
        order = sorted(range(4),key=lambda j:-cuts[j][1])
        if cuts[order[1]][1]==cuts[order[2]][1]:
            return {}
        pairs = [order[:2],order[2:]]
    else:
        pairs = combinations(range(4),2)
    costs = {}
    for pair in pairs:
        comp = sorted(set(range(4))-set(pair))
        p,q = lag(*(cuts[i] for i in pair)),lag(*(cuts[i] for i in comp))
        costs[tuple(sorted(pair))] = abs(p-refs[0])+abs(q-refs[1])
    return costs


def replay():
    for q in queries:
        m = marks[key(q)]
        c = chain[key(q)]
        assert [x['group'] for x in m]==['0','0','1','1']
        names = q['names'].split()
        refs = [float(q['median0']),float(q['median1'])]
        truth = (0,1) if q['first']==names[0] else (2,3)
        if truth==(2,3):
            refs.reverse()
        for position in ['anchor','center']:
            if position=='center' and c['complete']=='0':
                continue
            cuts = []
            for x in m:
                t = int(x[position])
                assert x['clip']==q['clip'+x['group']]
                assert x['anchor'] in q['anchors'+x['group']].split()
                cuts.append(feature(audio[x['clip']][t-88:t+353]))
            for i in range(2):
                check = c[('original' if position=='anchor' else 'moved')+str(i)]
                assert lag(*cuts[2*i:2*i+2])==int(check)
            for method in ['joint','level']:
                costs = solve(cuts,refs,method=='level')
                for perm in permutations(range(4)):
                    alt = solve([cuts[i] for i in perm],refs,method=='level')
                    assert costs=={tuple(sorted(perm[i] for i in pair)):v for pair,v in alt.items()}
                best = [p for p,v in costs.items() if v==min(costs.values())]
                groups = {tuple(sorted((p,tuple(sorted(set(range(4))-set(p)))))) for p in best}
                known = len(groups)==1
                correct = known and best[0] in [(0,1),(2,3)]
                issued = len(best)==1
                exact = issued and best[0]==truth
                yield dict(component=q['component'],second=q['second'],day=q['day'],names=q['names'],
                           complete=int(c['complete']),position=position,method=method,
                           truth=''.join(map(str,truth)),costs=' '.join(f'{a}{b}/{v}' for (a,b),v in sorted(costs.items())),
                           partition=int(correct),wrong_partition=int(known and not correct),
                           split_tie=int(not known),name_tie=int(known and not issued),
                           issued=int(issued),exact=int(exact),false=int(issued and not exact),
                           reversed=int(issued and correct and not exact),
                           wrong_split=int(issued and not correct),refused=int(not issued))


def summarize(rows):
    for sample in ['original','shared','shifted']:
        for method in ['joint','level']:
            data = [r for r in rows if r['method']==method and
                    (r['position']=='center')==(sample=='shifted') and (sample=='original' or r['complete'])]
            subsets = [('all','',data)]
            for attr in ['day','names']:
                for k in sorted({r[attr] for r in data}):
                    subsets.append((attr,k,[r for r in data if r[attr]==k]))
                    if attr=='day':
                        subsets.append(('drop_day',k,[r for r in data if r[attr]!=k]))
            for scope,k,sub in subsets:
                yield dict(sample=sample,method=method,scope=scope,key=k,n=len(sub),
                           components=len({r['component'] for r in sub}),
                           **{field:sum(r[field] for r in sub) for field in list(rows[0])[9:]})


rows = list(replay())
assert len(rows)==60
write('decisions',rows)
write('summary',list(summarize(rows)))
