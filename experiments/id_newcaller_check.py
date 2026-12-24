"""Independent T-2529 post-score screen and AUC check. No fitting."""
import csv
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from itertools import combinations, product
from pathlib import Path
from statistics import mean
import sys

here = Path(__file__).resolve().parent


def read(path):
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


# Exhaustive integer comparison, independent of the sorted decimal screen.
source = read(Path(sys.argv[1])/'S01/DominicaCodas.csv')
groups = defaultdict(list)
keys = []
for i,r in enumerate(source):
    d = datetime.strptime(r['Date'].replace('/','-'),'%d-%m-%Y').date().isoformat()
    n = int(r['nClicks'])
    gaps = [Decimal(r[f'ICI{j}'] or 0)*10**12 for j in range(1,n)]
    assert all(v==int(v) for v in gaps)
    if gaps:
        groups[d,n].append((i,tuple(map(int,gaps))))
    keys.append((d,r['Unit'],r['CodaType'].upper(),str(n),r['IDN']))
excluded = set()
witness = False
audit = {}
for (d,n),g in groups.items():
    pairs = conflicts = 0
    removed,disputed = set(),set()
    for (i,x),(j,y) in combinations(g,2):
        delta = max(abs(a-b) for a,b in zip(x,y))
        if delta>=2_000_000_000:
            continue
        removed.update((i,j))
        pairs += 1
        a,b = keys[i][-1],keys[j][-1]
        if a!=b and all(len(w)==4 and w.isdigit() and int(w)>0 for w in (a,b)):
            conflicts += 1
            disputed.update((i,j))
        if (source[i]['codaNUM2018'],source[j]['codaNUM2018'])==('8517','8611'):
            assert (d,n,a,b,delta)==('2014-04-29',5,'6052','5759',25_000_000)
            witness = True
    if pairs:
        audit[d,str(n)] = (pairs,len(removed),conflicts,len(disputed))
    excluded.update(removed)
assert witness
assert audit=={(r['day'],r['n']):tuple(int(r[k]) for k in ('pairs','removed','disputed_pairs','disputed_rows'))
               for r in read(here/'id-newcaller-screen.csv')}
expected = Counter()
for i,(d,u,t,n,w) in enumerate(keys):
    if i in excluded or not (3<=int(n)<=10 and len(u)==1 and u.isalpha() and t and 'NOISE' not in t
                              and len(w)==4 and w.isdigit() and int(w)>0):
        continue
    if all(round(float(source[i][k] or 0),4)>0 for k in ['Duration']+[f'ICI{j}' for j in range(1,int(n))]):
        expected[d,u,t,n,w]+=1
for study in ('caller','global','scatter','reject'):
    queries = read(here/f'id-new{study}-queries.csv')
    assert expected==Counter(tuple(r[k] for k in ('day','unit','kind','n','name')) for r in queries)

# Rebuild comparisons from query rows without using the saved pair table.
cells = defaultdict(list)
for r in read(here/'id-newcaller-queries.csv'):
    if int(r['size'])>=2:
        cells[r['day'],r['unit'],r['kind'],r['n']].append(r)
summary = read(here/'id-newcaller-summary.csv')[0]
for metric in ('shape','duration'):
    contrasts = defaultdict(list)
    for cell,g in cells.items():
        for a,b in product(g,g):
            if a['status']=='known' or b['status']!='known':
                continue
            delta = float(a[metric])-float(b[metric])
            contrasts[cell,(a['name'],b['name'])].append(.5 if abs(delta)<=1e-12 else int(delta>0))
    dates,pairs = defaultdict(list),defaultdict(list)
    for (cell,pair),v in contrasts.items():
        # This corrected panel has one mixed cell per day and one date per pair.
        dates[cell[0]].append(mean(v))
        pairs[pair].append(mean(v))
    assert len({c for c,p in contrasts})==len(dates)==7 and len(contrasts)==len(pairs)==11
    for key,g in [('day',dates),('pair',pairs)]:
        auc = mean(map(mean,g.values()))
        assert abs(auc-float(summary[metric+'_'+key]))<1e-12
        print(metric,key,auc)
print('Rows screened, excluded, eligible',len(source),len(excluded),sum(expected.values()))
