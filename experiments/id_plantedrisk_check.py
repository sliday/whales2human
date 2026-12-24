"""Reconstruct agreed trains and weighted selection by ordered positions."""
from collections import Counter
import csv
from fractions import Fraction as F
from pathlib import Path
import sys

def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))

root = Path(sys.argv[1])
here = Path(__file__).parent
rows = read(here/'id-plantedrisk-decisions.csv')
summary = read(here/'id-plantedrisk-summary.csv')
raw = {}
for r in read(root/'planted.csv'):
    if not r['first_ms'] or not r['second_ms']:
        continue
    a,b = map(F,(r['first_ms'],r['second_ms']))
    if abs(a-b)<=F(3,10):
        raw[r['seed'],r['whale'],r['train']] = r
assert len(rows)==len(raw)==125
for r in rows:
    a = raw.pop((r['seed'],r['source'].split('-')[1],r['train']))
    x,y = map(F,(a['first_ms'],a['second_ms']))
    assert F(r['gap'])==abs(x-y) and int(r['clicks'])==int(a['clicks_used'])
    for k in ('sound','whale'):
        for c in (15,30):
            bad = a['one_pulse']=='0' and abs(x+y-2*F(a[k+'_ms']))>F(c,50)
            assert int(r[k+str(c)])==bad
assert not raw

def verify(data,key,by):
    ordering = sorted(data,key=lambda r:F(r['gap']) if key=='gap' else -F(r['clicks']))
    n = Counter(r[by] for r in data) if by!='train' else None
    size = [F(1,n[r[by]]) if n else 1 for r in ordering]
    budget = F(4,5)*sum(size)
    output = 0
    i = 0
    while i<len(data):
        j = i+1
        while j<len(data) and ordering[j][key]==ordering[i][key]:
            j += 1
        mass = sum(size[i:j])
        take = max(0,min(mass,budget))
        output += take*sum(size[t]*int(ordering[t]['sound30']) for t in range(i,j))/mass
        budget -= take
        i = j
    assert budget==0
    return output

checked = 0
for r in summary:
    if r['rule'] not in ('gap','clicks') or r['group']!='all':
        continue
    sample = rows
    if r['split']!='total':
        key,value = r['split'][5:].split('=')
        sample = [x for x in rows if x[key]!=value]
    expected = verify(sample,r['rule'],r['scheme'])
    assert abs(float(expected)-float(r['sound30']))<1e-10
    checked += 1
print(len(rows),'decisions and',checked,'weighted or deletion rankings verified')

strata = read(here/'id-plantedrisk-strata-summary.csv')
checked = 0
for r in strata:
    if r['rule'] not in ('gap','clicks') or r['cell']!='pooled':
        continue
    batch = rows
    if r['split']!='all':
        key,value = r['split'][5:].split('=')
        batch = [x for x in rows if x[key]!=value]
    cells = {(x['recorder'],x['kind']) for x in batch}
    expected = sum(verify([x for x in batch if (x['recorder'],x['kind'])==c],r['rule'],'train')
                   for c in cells)
    assert abs(float(expected)-float(r['sound30']))<1e-10
    checked += 1
print(checked,'stratified rankings verified')
