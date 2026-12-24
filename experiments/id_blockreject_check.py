"""Recount date-deletion outcomes and confidence ranking by trial."""
from collections import defaultdict
import csv
from fractions import Fraction
from pathlib import Path

with Path(__file__).with_name('id-blockreject-decisions.csv').open() as f:
    data = list(csv.DictReader(f))

for panel in ('all','clean'):
    groups = defaultdict(list)
    for r in data:
        if r['panel']==panel:
            groups[r['day'],r['omit']].append(r)
    totals = defaultdict(lambda:[0,0,0,0])
    mask = defaultdict(lambda:[0,0])
    for (day,omit),rows in groups.items():
        scores = [float(r['score']) for r in rows]
        survivors = sum(v>=.9 and not r['failed'] for r,v in zip(rows,scores))
        for r,v in zip(rows,scores):
            issued = v>=.9
            kept = issued and not r['failed']
            available = survivors-sum(other>v for other in scores)
            credit = min(1,max(0,Fraction(available,scores.count(v))))
            assert int(issued)==int(r['issued']) and int(kept)==int(r['kept'])
            assert abs(float(credit)-float(r['control']))<1e-10
            group = 'absent' if r['label']==omit else 'right' if r['label']==r['winner'] else 'wrong'
            totals[group] = [a+b for a,b in zip(totals[group],[1,issued,kept,credit])]
            if group=='absent':
                mask[day][0] += kept
                mask[day][1] += credit
    print(panel,len(groups),'folds. trials issued stable equal-count')
    for k in ('absent','right','wrong'):
        print(k,*totals[k])
    for d in sorted(mask):
        print(d,*mask[d])

with Path(__file__).with_name('id-blockreject-winner.csv').open() as f:
    winner = list(csv.DictReader(f))
assert len(winner)==len(data)
for p in ('all','clean'):
    errors = lost = 0
    for a,b in zip(data,winner):
        assert all(a[k]==b[k] for k in ('panel','day','clip','label','omit','winner','issued'))
        if a['panel']!=p or a['issued']!='1':
            continue
        if a['label']==a['omit']:
            assert b['kept']=='1'
            errors += 1
        elif a['winner']==a['label'] and b['kept']=='0':
            lost += 1
    print(p,'masked names retained',errors,'correct names lost',lost)
