"""Exact random-choice expectations and conditional full-set count distribution."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from pathlib import Path


here = Path(__file__).resolve().parent
sets = defaultdict(list)
with (here/'id-setconsistency-candidates.csv').open() as f:
    for row in csv.DictReader(f):
        sets[row['component']].append(row)
print('list sizes',sorted(Counter(len(v) if v[0]['rank']!='0' else 0 for v in sets.values()).items()))
print('model rule marks full doubles calls correct singles')
for model in ('S04','Remote'):
    distribution = [Fraction(1)]
    for rule in ('first','uniform','maximum'):
        totals = [Fraction() for _ in range(6)]
        for choices in sets.values():
            if rule=='first':
                selected = choices[:1]
            elif rule=='maximum':
                selected = [max(choices,key=lambda r:float(r[model] or -1))]
            else:
                selected = choices
                p = Fraction(sum(int(r['matches'])==7 for r in choices),len(choices))
                a,b = distribution+[0],[0]+distribution
                distribution = [(1-p)*x+p*y for x,y in zip(a,b)]
            for r in selected:
                hits,n,gate = int(r['matches']),int(r['rows']),int(r[model+'_issue'])
                values = [hits,int(hits==7),int(hits==7 and n==2),gate,
                          Fraction(r['credit'])*gate,int(n==1)*gate]
                for i,v in enumerate(values):
                    totals[i] += Fraction(v)/len(selected)
        print(model,rule,*[round(float(v),6) for v in totals])
    assert sum(distribution)==1
    print('uniform probability at or below observed full sets',float(sum(distribution[:int(totals[1])+1])))
