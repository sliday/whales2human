# Structure of the table only: no coda type is looked at by region or repertoire.
# usage: second_structure.py INPUT.csv
import csv, hashlib, io, sys
from collections import Counter, defaultdict
P=sys.argv[1]
raw=open(P,'rb').read()
assert hashlib.sha256(raw).hexdigest()=='67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71'
print('BOM' if raw[:3]==b'\xef\xbb\xbf' else 'no BOM', 'non-ascii bytes', sum(b>127 for b in raw))
R=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
print(len(R),'rows; unique codanum',len({r['codanum'] for r in R}))
for c in ('loc','socunit','codacontam','dialectname','codatype','month','year'):
    print(c,sorted(Counter(r[c] for r in R).items()))
g=defaultdict(list)
for r in R: g[r['grpvar']].append(r)
print('groups',len(g),'with >=25',sum(len(v)>=25 for v in g.values()))
for c in ('loc','socunit','dialectname','date','year'):
    print('groups with several',c,[(k,len(v),sorted({r[c] for r in v})) for k,v in g.items() if len({r[c] for r in v})>1])
well={k for k,v in g.items() if len(v)>=25}
print('unit strings, well sampled',sorted({r['socunit'] for k in well for r in g[k]}))
print('unit strings, others',sorted({(k,r['loc'],r['socunit'],len(v)) for k,v in g.items() if k not in well for r in v}))
print('cells with outer spaces',sum(any(x!=x.strip() for x in r.values()) for r in R))
print('date column disagrees with y/m/d',sum(r['date']!=f"{r['month']}/{r['day']}/{r['year']}" for r in R))
