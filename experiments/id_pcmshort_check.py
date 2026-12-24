"""Rebuild the broadest graph after the label-free short-run search."""
from pathlib import Path
from collections import defaultdict
from hashlib import sha256
import csv
import sys
here=Path(__file__).resolve().parent


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def graph(files,edges):
    g={i:i for i in files}
    for i,j in sorted(edges):
        a,b=g[i],g[j]
        g={k:a if v==b else v for k,v in g.items()}
    return g


r=read(here/'id-pcmshort-all.csv','c57f4055af1861fb04c3308a0aadb5bbc8d380bf89313ad462a2611cc0575940')
edges={(int(v['a']),int(v['b'])) for v in r if v['reverse']=='0'}
old={(int(v['a']),int(v['b'])) for v in read(Path(sys.argv[1]),'2a9a0c14138c52f5b766816dad8da01102d04c45bfc88bea74ec0f5bfbd84aae')}
f={int(v['clip']):v for v in read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')}
g=graph(range(1,363),edges)
h=graph(f,old)
assert all((g[i]==g[j])==(h[i]==h[j]) for i in f for j in f)
print('direct labelled same-day cross-day date-unavailable',sum(i in f and j in f and f[i]['day']==f[j]['day'] for i,j in edges),
      sum(i in f and j in f and f[i]['day']!=f[j]['day'] for i,j in edges),sum(i not in f or j not in f for i,j in edges))
print('same-date cross-date unlabelled candidate pairs',
      sum(f[i]['day']==f[j]['day'] for i in f for j in f if i<j),
      sum(f[i]['day']!=f[j]['day'] for i in f for j in f if i<j),362*361//2-231*230//2)
folds=defaultdict(set)
for v in read(Path(sys.argv[2]),'105fc4e594842144f0b58c7ae23d0625a8ad4fc501deb0ab0f6279a58ce0059d'):
    folds[v['date'],v['omit']].add(int(v['clip']))
for (day,name),query in folds.items():
    past={i for i in f if f[i]['day']<day}
    hidden={i for i in past if f[i]['label']==name}
    tr=past-{i for i in past if h[i] in {h[k] for k in hidden}}
    assert not {g[i] for i in tr}&{g[j] for j in query|hidden}
print('verified unchanged folds and query trials',len(folds),sum(map(len,folds.values())))
