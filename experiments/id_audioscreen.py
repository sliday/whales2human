"""Reapply the recording screen to every row before retaining scored triples."""
from collections import defaultdict
from datetime import datetime
import csv
from decimal import Decimal
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-audioscreen-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


meta = read(root/'id-audioindependence-components.csv',
            '9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')
dc = dict(enumerate(read(root/'S01/DominicaCodas.csv',
            '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'),2))
groups = defaultdict(list)
for i,r in dc.items():
    d = datetime.strptime(r['Date'].replace('-','/'),'%d/%m/%Y').date()
    n = int(r['nClicks'])
    if n>=2:
        groups[d,n].append((i,tuple(Decimal(r[f'ICI{j}']) for j in range(1,n))))
bad = set()
pairs = []
limit = Decimal('0.002')
for items in groups.values():
    for (i,g),(j,h) in combinations(items,2):
        if all(abs(a-b)<limit for a,b in zip(g,h)):
            bad.update((i,j))
            pairs.append((i,j))
assert (len(dc),len(pairs),len(bad))==(8719,498,861)
linked = {int(r['line']):int(r['clip']) for r in meta}
assert len(linked)==len(meta)==231
drop = {linked[i] for i in bad.intersection(linked)}
write('clips',[dict(clip=i,keep=int(i not in drop)) for i in sorted(linked.values())])
print('Excluded',len(drop),sorted(drop))
touch = [(i,j) for i,j in pairs if i in linked or j in linked]
assert len(touch)==1 and drop=={171,190}
assert all(i in linked and j in linked and dc[i]['IDN']!=dc[j]['IDN'] for i,j in touch)
triples = read(Path(sys.argv[2]),
               '0577b6c6125720a7870f119520cc6578798a120e04d190298ebc6c2a0d6008fd')
roles = ('query','same','rival')
retained = [r for r in triples if all(int(r[k]) not in drop for k in roles)]
assert len(triples)==2955 and len(retained)==2656
print('Trials',len(retained),'queries',len({r['query'] for r in retained}),
      'dates',len({r['day'] for r in retained}))
