"""Reweight existing calls once per recording within each mask."""
from collections import defaultdict, Counter
import csv
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import sys

here = Path(__file__).parent


def read(name,digest):
    path = Path(name)
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


anchors = read(sys.argv[1],'5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
freq = Counter(r['window'] for r in anchors)
drop = {r['component'] for r in anchors if freq[r['window']]>1}
component = {}
for r in anchors:
    assert component.setdefault(r['clip'],r['component'])==r['component']
size = Counter(component.values())
assert len(component)==231 and len(size)==173
first = {c:min(int(i) for i in component if component[i]==c) for c in size}

data = read(sys.argv[2] if len(sys.argv)>2 else here/'id-galleryjack-decisions.csv',
            '94ca34d2e7fd86ca92b091004edc9e13f065d01d19240ac789c7c9a5fd3fff3f')
groups = defaultdict(list)
for r in data:
    c = component[r['clip']]
    r.update(component=c,shared=int(c in drop),first=int(first[c]==int(r['clip'])),size=size[c])
    groups[r['day'],r['omit']].append(r)


def allocation():
    for (day,omit),rows in groups.items():
        seen = Counter(r['component'] for r in rows)
        assert all(seen[c]==size[c] for c in seen)
        panel = 'natural' if omit=='none' else 'masks'
        for selection in ('all','clean'):
            for method in ('clip','component','first'):
                pool = []
                for r in rows:
                    if selection=='clean' and r['shared']:
                        continue
                    w = {'clip':1,'first':r['first'],'component':Fraction(1,r['size'])}[method]
                    if w:
                        pool.append(dict(panel=panel,selection=selection,method=method,
                                         **r,mass=Fraction(w),veto=Fraction(w)*int(r['kept']),
                                         gap_keep=Fraction(0)))
                budget = sum(r['veto'] for r in pool)
                ranks = defaultdict(list)
                for r in pool:
                    if int(r['base']):
                        ranks[float(r['gap'])].append(r)
                for gap in sorted(ranks,reverse=True):
                    group = ranks[gap]
                    total = sum(r['mass'] for r in group)
                    take = min(budget,total)
                    for r in group:
                        r['gap_keep'] = r['mass']*take/total
                    budget -= take
                assert budget==0
                yield from pool


def summarize(rows):
    for panel in ('natural','masks'):
        for method in ('clip','component','first'):
            for selection in ('all','clean'):
                key = (panel,method,selection)
                x = [r for r in rows if (r['panel'],r['method'],r['selection'])==key]
                subsets = [('all','',x)]
                for d in sorted({r['day'] for r in data}):
                    subsets.extend([('date',d,[r for r in x if r['day']==d]),
                                    ('drop',d,[r for r in x if r['day']!=d])])
                for scope,day,part in subsets:
                    for rule in ('veto','gap_keep'):
                        counts = {k:float(sum(r[rule] for r in part if r['result']==k))
                                  for k in ('hit','wrong','hidden','natural')}
                        yield dict(panel=panel,method=method,selection=selection,scope=scope,
                                   day=day,rule=rule,mass=float(sum(r['mass'] for r in part)),
                                   calls=float(sum(r[rule] for r in part)),**counts,
                                   blocks=len({r['component'] for r in part}),
                                   hit_blocks=len({r['component'] for r in part if r[rule] and r['result']=='hit'}))


def save(kind,rows):
    with (here/f'id-gallerydepend-{kind}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


rows = list(allocation())
save('weights',[{k:r[k] for k in ('panel','method','selection','day','omit','component','clip',
                                  'size','shared','first','result','mass','veto','gap_keep')} for r in rows])
save('summary',list(summarize(rows)))
print(len(drop),sum(size[c] for c in drop))
