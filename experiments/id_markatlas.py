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
    with (here/f'id-markatlas-{label}.csv').open('w',newline='') as f:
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
pool = set(rows)
panels = {'all':pool,'unshared':pool-shared,'singleton':single,
          'unique':{i for i in single if nopts[i]==1}}
counts,details,inventory = [],[],[]
for stage,p in panels.items():
    by = Counter((rows[i]['label'],rows[i]['day'],rows[i]['type']) for i in p)
    for (n,d,t),size in sorted(by.items()):
        inventory.append(dict(stage=stage,label=n,date=d,kind=t,n=size))
    repeated = []
    for a,b in combinations(ids,2):
        days = {d for n,d,t in by if n==a}&{d for n,d,t in by if n==b}
        shared = defaultdict(list)
        for n,d,t in sorted(by):
            if n==a and by[b,d,t]:
                shared[t].append(d)
                details.append(dict(stage=stage,a=a,b=b,kind=t,date=d,na=by[a,d,t],nb=by[b,d,t]))
        rep = sorted(t for t in shared if len(shared[t])>=2)
        repeated.extend((a,b,t) for t in rep)
        counts.append(dict(stage=stage,a=a,b=b,days=len(days),same_type_days=len({d for ds in shared.values() for d in ds}),
            cells=sum(map(len,shared.values())),types=len(shared),repeated=len(rep),forms='|'.join(rep)))
    print(stage,len(p),[sum(rows[i]['label']==n for i in p) for n in ids],
          'pairs with shared date, same type, repeated type',*[sum(r[k]>0 for r in counts if r['stage']==stage)
              for k in ('days','cells','repeated')],repeated)
print('labels',ids)
write('pairs',counts)
write('cells',details)
write('inventory',inventory)
