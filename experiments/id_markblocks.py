"""Audit simultaneous two-label support before scoring."""
from pathlib import Path
from collections import defaultdict, Counter
from hashlib import sha256
import csv
import sys
from itertools import combinations

here = Path(__file__).resolve().parent
base,sets = map(Path,sys.argv[1:])
def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

def write(label,rows):
    with (here/f'id-markblocks-{label}.csv').open('w',newline='') as f:
        w = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

source = read(base/'S01/DominicaCodas.csv','53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45')
print('source columns',list(source[0]))
features = read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')
edges = read(base/'id-pcmfolds-edges.csv','2a9a0c14138c52f5b766816dad8da01102d04c45bfc88bea74ec0f5bfbd84aae')
anchors = read(base/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
opts = read(sets,'b549866f27807613b126f7af78eb258afbb83232ff4ac841ba0be1724c1f34da')
nopts = Counter(r['clip'] for r in opts)
rows = {r['clip']:r for r in features}
g = {i:i for i in rows}
for edge in edges:
    a,b = g[edge['a']],g[edge['b']]
    g = {i:min(a,b,key=int) if u in (a,b) else u for i,u in g.items()}
h = {r['clip']:r['component'] for r in anchors}
w = defaultdict(set)
for r in anchors:
    w[r['window']].add(r['clip'])
shared = set().union(*(s for s in w.values() if len(s)>1))
assert len(set(g.values()))==172 and len(set(h.values()))==173 and set(g)==set(h)==set(nopts)
for graph in (g,h):
    assert all(len({rows[i]['day'] for i in rows if graph[i]==v})==1 for v in set(graph.values()))
single = {i for i in rows if Counter(g.values())[g[i]]==Counter(h.values())[h[i]]==1}
assert len(single)==126 and not single&shared
ids = sorted({r['label'] for r in features})
assert len(ids)==5
union = g.copy()
for val in set(h.values()):
    attached = {union[i] for i in rows if h[i]==val}
    union = {i:min(attached,key=int) if u in attached else u for i,u in union.items()}
assert all(len({union[i] for i in s})==1 for s in w.values())
blocks = []
panels = {k:set() for k in ('minimum','first','last','maximum')}
for u in sorted(set(union.values()),key=int):
    members = sorted((i for i in rows if union[i]==u),key=int)
    labels = sorted({rows[i]['label'] for i in members})
    assert len({rows[i]['day'] for i in members})==1
    choices = [i for i in members if nopts[i]==1] if len(labels)==1 else []
    types = sorted({rows[i]['type'] for i in choices})
    reason = 'mixed' if len(labels)>1 else 'ambiguous' if not choices else 'eligible'
    if choices:
        panels['first'].add(choices[0])
        panels['last'].add(choices[-1])
        panels['maximum'].update(choices)
        if len(types)==1:
            panels['minimum'].add(choices[0])
    blocks.append(dict(block=u,day=rows[u]['day'],size=len(members),members='|'.join(members),
                       labels='|'.join(labels),decision=reason,choices='|'.join(choices),types='|'.join(types)))
write('blocks',blocks)
print('blocks',len(blocks))
for reason in ('mixed','ambiguous','eligible'):
    sub = [r for r in blocks if r['decision']==reason]
    print(reason,len(sub),sum(r['size'] for r in sub))
print('choice blocks',[(r['choices'],r['types']) for r in blocks if '|' in r['choices']])
summary,detail = [],[]
for a,b in combinations(ids,2):
    possible = {}
    out = dict(a=a,b=b)
    for tag,p in panels.items():
        def cells(n):
            return {(rows[i]['day'],rows[i]['type']) for i in p if rows[i]['label']==n}
        possible[tag] = cells(a)&cells(b)
        ct = Counter(k for d,k in possible[tag])
        out[tag+'_maxdays'] = max(ct.values(),default=0)
        out[tag+'_cells'] = len(possible[tag])
        out[tag+'_repeats'] = sum(v>=2 for v in ct.values())
    summary.append(out)
    for d,t in sorted(possible['maximum']):
        detail.append(dict(a=a,b=b,day=d,type=t,**{k:int((d,t) in v) for k,v in possible.items()}))
write('pairs',summary)
write('cells',detail)
for tag,p in panels.items():
    print(tag,len(p),len({union[i] for i in p}),sum(r[tag+'_cells'] for r in summary),
          sum(r[tag+'_repeats'] for r in summary))
