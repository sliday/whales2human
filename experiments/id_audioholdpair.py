"""Count whole label-day assignments preserving the unordered comparison graph."""
import csv
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from itertools import combinations, permutations, product
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
root, clips, triples = map(Path,sys.argv[1:])


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-audioholdpair-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


meta = read(root/'id-audioindependence-components.csv',
            '9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')
dc = dict(enumerate(read(root/'S01/DominicaCodas.csv',
            '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'),2))
marks = defaultdict(list)
for r in read(root/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69'):
    marks[int(r['clip'])].append(int(r['local']))
keep = {int(r['clip']) for r in read(clips,'ceda78799c10096e0b46d2cd72505e86df4b8a5ae3fc52bf4485824325e4a427')
        if int(r['keep'])}
reference = {(int(r['query']),int(r['same']),int(r['rival']))
             for r in read(triples,'0577b6c6125720a7870f119520cc6578798a120e04d190298ebc6c2a0d6008fd')
             if {int(r[k]) for k in ('query','same','rival')}<=keep}
roster = defaultdict(set)
eligible = defaultdict(list)
block,component,duration = {},{},{}
for r in meta:
    i = int(r['clip'])
    if i not in keep:
        continue
    s = dc[int(r['line'])]
    assert r['label']==s['IDN']
    roster[r['day']].add(r['label'])
    block[i] = r['day'],r['label']
    component[i] = r['component']
    duration[i] = Decimal(s['Duration'])
    m = marks[i]
    if (len(m)>=4 and min(b-a for a,b in zip(m,m[1:]))>=486
            and s['CodaType'].lower() not in ('','0','na','unknown')):
        eligible[s['CodaType'],int(s['nClicks']),len(m)].append(i)
assert len(block)==len(keep)==229
edges = Counter()
matches = set()
for group in eligible.values():
    for a,b in combinations(group,2):
        if block[a][0]!=block[b][0] or block[a]==block[b]:
            continue
        for q in group:
            if block[q][0]<=block[a][0] or len({component[i] for i in (q,a,b)})!=3:
                continue
            lengths = [duration[i] for i in (q,a,b)]
            if max(lengths)>Decimal('1.10')*min(lengths):
                continue
            x,y = sorted((a,b),key=lambda i:(block[i][1]!=block[q][1],block[i][1]))
            present = block[q][1]==block[x][1]
            if present:
                matches.add((q,x,y))
            edges[block[q],block[x],block[y],present] += 1
assert matches==reference and len(matches)==2656
positive = [k for k in edges if k[-1]]
negative = [k for k in edges if not k[-1]]
days = sorted(roster)
maps = []
for d in days:
    names = sorted(roster[d])
    maps.append([dict(zip([(d,w) for w in names],p)) for p in permutations(names)])
counts = dict(strict=Counter(),admitted_only=Counter())
active = {b for q,x,y,_ in positive for b in (q,x,y)}

total = 0
for parts in product(*maps):
    total += 1
    assign = {k:v for m in parts for k,v in m.items()}
    if not all(assign[q] in (assign[x],assign[y]) for q,x,y,_ in positive):
        continue
    flips = tuple(assign[q]==assign[y] for q,x,y,_ in positive)
    counts['admitted_only'][flips] += 1
    if all(assign[q] not in (assign[x],assign[y]) for q,x,y,_ in negative):
        counts['strict'][flips] += 1
        assert all(assign[b]==b[1] for b in active)

rows = []
for panel,c in counts.items():
    movable = [k for i,k in enumerate(positive) if any(f[i] for f in c)]
    rows.append(dict(panel=panel,total=total,valid=sum(c.values()),orientations=len(c),
                     unchanged=c[(False,)*len(positive)],positive=len(positive),negative=len(negative),
                     admitted=len(matches),excluded=sum(edges[k] for k in negative),
                     movable_blocks=len(movable),movable_trials=sum(edges[k] for k in movable)))
write('summary',rows)
print(rows)
write('blocks',[dict(day=q[0],name=q[1],earlier=x[0],other=y[1],trials=edges[k],
                     **{panel:sum(v for f,v in c.items() if f[i]) for panel,c in counts.items()})
                for i,k in enumerate(positive) for q,x,y,_ in [k]])
