"""Reassign whole enrolled ID blocks while keeping stable outputs fixed."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import permutations, product
from pathlib import Path
import csv
import sys

here = Path(__file__).resolve().parent


def read(path,digest):
    assert sha256(Path(path).read_bytes()).hexdigest()==digest
    with open(path) as f:
        return list(csv.DictReader(f))


def write(label,records):
    with (here/f'id-offerblocks-{label}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=records[0],lineterminator='\n')
        out.writeheader()
        out.writerows(records)


queries = read(sys.argv[1],'c4859878e435ef8f389be4e15e67be034dc8e43b22db98334488d73ffdf1ed39')
cells = read(sys.argv[2],'6dd9cd94ee6cb568dcfb894e4e25229f680d76183415552e90abb5af84628748')
def key(r):
    return r['day'],r['unit'],r['kind'],r['n']


selected = {key(r):r for r in cells if r['panel']=='all' and r['hit_cells']=='1'}
groups = defaultdict(list)
for r in queries:
    if key(r) in selected:
        assert r['known']=='1'
        groups[key(r)].append((r['name'],r['winner'] if r['stable']=='1' else ''))
assert len(groups)==len(selected)==4 and sum(map(len,groups.values()))==143
blocks = []
options = {}
for k,rows in sorted(groups.items()):
    names = sorted({w for w,y in rows})
    outputs = Counter(y for w,y in rows if y)
    assert len(outputs)==1 and set(outputs)<=set(names)
    for w in names:
        blocks.append(dict(day=k[0],unit=k[1],kind=k[2],name=w,
                           calls=sum(i==w for i,y in rows),output=next(iter(outputs)),
                           issues=sum(i==w and bool(y) for i,y in rows)))
    options[k] = []
    for perm in permutations(names):
        mapping = dict(zip(names,perm))
        hits = sum(mapping[w]==y for w,y in rows)
        expect = Fraction(sum(outputs[mapping[w]] for w,y in rows),len(rows))
        if list(perm)==names:
            assert hits==int(selected[k]['hit']) and abs(float(expect)-float(selected[k]['hit_expected']))<1e-10
        options[k].append((mapping,hits,expect))
write('blocks',blocks)


def consistent(combo):
    mapping = {}
    for part,_,_ in combo:
        for i,j in part.items():
            if mapping.setdefault(i,j)!=j:
                return False
    return len(set(mapping.values()))==len(mapping)


summary,assignments = [],[]
def report(scope,value,keys):
    for mode in ('by_date','consistent'):
        values = []
        for combo in product(*(options[k] for k in keys)):
            if mode=='consistent' and not consistent(combo):
                continue
            hits = sum(h for m,h,e in combo)
            expected = sum(e for m,h,e in combo)
            gain = hits-expected
            rate = sum((h-e)/len(groups[k]) for k,(m,h,e) in zip(keys,combo))/len(keys)
            values.append((hits,expected,gain,rate))
            if scope in ('all','unit'):
                mappings = ' '.join(k[0]+'/'+'-'.join(m.values()) for k,(m,h,e) in zip(keys,combo))
                assignments.append(dict(scope=scope,value=value,mode=mode,permutation=mappings,
                                        hits=hits,expected=str(expected),gain=str(gain),rate=str(rate)))
        h,e,g,r = values[0]
        summary.append(dict(scope=scope,value=value,mode=mode,cells=len(keys),
            labels=len({w for k in keys for w,_ in groups[k]}),
            blocks=sum(len(options[k][0][0]) for k in keys),
            calls=sum(len(groups[k]) for k in keys),hits=h,expected=float(e),gain=float(g),
            rate=float(r),assignments=len(values),unique_gain=len({v[2] for v in values}),
            gain_tail=sum(v[2]>=g for v in values),rate_tail=sum(v[3]>=r for v in values),
            mean_gain=float(sum(v[2] for v in values)/len(values))))


report('all','all',list(options))
for u in sorted({k[1] for k in options}):
    report('unit',u,[k for k in options if k[1]==u])
for d in sorted({k[0] for k in options}):
    report('date',d,[k for k in options if k[0]==d])
    report('omit',d,[k for k in options if k[0]!=d])
write('summary',summary)
write('assignments',assignments)
