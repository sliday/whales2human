"""Post-review disputed wearer exclusions without bridging over marks."""
from collections import defaultdict
from contextlib import redirect_stdout
from decimal import Decimal as D
from itertools import combinations
import os
from pathlib import Path
from runpy import run_path
import sys

if len(sys.argv)!=2:
    raise SystemExit('credits.py DATA')
with open(os.devnull,'w') as sink, redirect_stdout(sink):
    base = run_path(str(Path(__file__).with_name('run.py')))
tags = defaultdict(set)
trains = defaultdict(list)
for i,r in base['meta'].items():
    tag = r['Tag']
    day = base['dates'][tag]
    tags[day].add(tag)
    n = int(r['nClicks'])
    if r['Whale']=='1' and 3<=n<=41:
        gaps = tuple(D(r[f'ICI{j}']) for j in range(1,n))
        if min(gaps)>0:
            trains[day,n].append((i,tag,gaps))
strict,closed = set(),set()
for group in trains.values():
    for (i,a,x),(j,b,y) in combinations(group,2):
        if a!=b:
            d = max(abs(s-t) for s,t in zip(x,y))
            if d<=D('.002'):
                closed.update((i,j))
            if d<D('.002'):
                strict.update((i,j))
print('disputed',len(strict),len(closed))
recent = {}
for k,v in base['blocks'].items():
    if k[0].year<2018:
        for b in v[1]:
            recent[b.row] = {z.row for z in v[1] if b.t-10<=z.t<b.t}

for name,bad,view in [('strict',strict,None),('inclusive',closed,None),
                      ('counts',strict,None),('first',strict,min),('last',strict,max)]:
    selected = []
    used = defaultdict(set)
    for r in base['main']:
        d,tag,i = r[:3]
        ids = r[7]+[i]
        if d.year<2018:
            if bad.intersection(ids) or (view and tag!=view(tags[d])):
                continue
            if name not in ('strict','inclusive') and bad.intersection(recent[i]):
                continue
        elif tag in ('sw140b_Coda_27','sw143a_Coda_8'):
            continue
        accept = used[tag].isdisjoint(ids)
        if accept:
            used[tag].update(ids)
        selected.append((*r[:6],accept,r[7]))
    print('screen',name)
    base['forecast'](selected,'main')
