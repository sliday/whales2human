"""Audit simultaneous two-label support before scoring."""
from pathlib import Path
from collections import defaultdict, Counter
from hashlib import sha256
import csv
import sys
from itertools import product

here = Path(__file__).resolve().parent
base,sets,decisions = map(Path,sys.argv[1:])
def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

def write(label,rows):
    with (here/f'id-marktwins-{label}.csv').open('w',newline='') as f:
        w = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

source = read(base/'S01/DominicaCodas.csv','53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45')
print('source columns',list(source[0]))
features = read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')
edges = read(base/'id-pcmfolds-edges.csv','2a9a0c14138c52f5b766816dad8da01102d04c45bfc88bea74ec0f5bfbd84aae')
anchors = read(base/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
opts = read(sets,'b549866f27807613b126f7af78eb258afbb83232ff4ac841ba0be1724c1f34da')
local = read(decisions,'565f2a057f32bc5c861873065f05c7823970af494f8a453489f999237562e79d')
nopts = Counter(r['clip'] for r in opts)
eligible = {r['clip'] for r in local if r['omit']=='none' and r['supported']=='1' and r['pair']=='5560-5561'}
ids = ('5560','5561')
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
pool = {i for i in rows if rows[i]['label'] in ids}
slices = {'all':pool,'unshared':pool-shared,'singleton':pool&single,
          'unique':{i for i in pool&single if nopts[i]==1}}
print('supported finalists',len(eligible),'actual finalist',len(eligible&pool))
out,counts = [],[]
for label,p in slices.items():
    by = defaultdict(set)
    for i in p:
        r = rows[i]
        by[r['day'],r['type'],r['label']].add(i)
    earlier = Counter()
    for d,t in sorted({(d,t) for d,t,n in by}):
        a,b = [by[d,t,n] for n in ids]
        out.append(dict(panel=label,day=d,type=t,n5560=len(a),n5561=len(b),prior=earlier[t],
                        contrasts=min(len(a),len(b)),final_contrasts=min(len(a&eligible),len(b&eligible)),
                        finals=len((a|b)&eligible)))
        if a and b:
            earlier[t]+=1
    print(label,'clips',len(p),'local',len(p&eligible),'shared type days',dict(earlier),
          'potential contrasts',sum(r['contrasts'] for r in out if r['panel']==label),
          'final contrasts',sum(r['final_contrasts'] for r in out if r['panel']==label))
for day in sorted({rows[i]['day'] for i in pool}):
    a,b = [{i for i in pool if rows[i]['day']==day and rows[i]['label']==n} for n in ids]
    for n,subset in zip(ids,[a,b]):
        counts.append(dict(day=day,name=n,clips=len(subset),pcm2141=len({g[i] for i in subset}),
               pcm2144=len({h[i] for i in subset}),shared_clips=len(shared&subset),
               singleton=len(single&subset),unique=len(slices['unique']&subset)))
    print(day,'mixed components and pairs 2141/2144',
          [(len({graph[i] for i in a}&{graph[i] for i in b}),sum(graph[i]==graph[j] for i,j in product(a,b)))
           for graph in (g,h)],'shared windows',sum(bool(s&a and s&b) for s in w.values()))
write('cells',out)
write('dates',counts)
