"""Reallocate confidence controls within each originally issued name."""
import csv
from collections import defaultdict
from pathlib import Path

here = Path(__file__).resolve().parent
with (here/'id-crosswindow-decisions.csv').open() as f:
    data = list(csv.DictReader(f))

groups = defaultdict(list)
for r in data:
    groups[r['panel'],r['date'],r['omit'],r['issued']].append(r)
for group in groups.values():
    n = sum(int(r['kept']) for r in group)
    scores = [float(r['slack']) for r in group]
    cut = sorted(scores,reverse=True)[n-1] if n else float('inf')
    tie = (n-sum(s>cut for s in scores))/max(1,scores.count(cut))
    for r,s in zip(group,scores):
        r['matched'] = tie if s==cut else int(s>cut)
    assert abs(sum(r['matched'] for r in group)-n)<1e-10


def show(panel,title,group):
    full = [r for r in group if r['omit']=='none']
    hits = [r for r in full if r['label']==r['issued']]
    swaps = [r for r in full if {r['label'],r['issued']}=={'5560','5561'}]
    masked = [r for r in group if r['label']==r['omit']]
    print(panel,title,*(f"{sum(float(r[k]) for r in rows):g}"
                        for rows in (full,hits,swaps,masked) for k in ('kept','matched')))


print('panel slice full_issues hits swaps masked_errors (each early/late then matched)')
for p in ('all','clean'):
    sub = [r for r in data if r['panel']==p]
    show(p,'total',sub)
    for name in sorted({r['issued'] for r in sub if r['issued']}):
        show(p,name,[r for r in sub if r['issued']==name])
    for day in sorted({r['date'] for r in sub}):
        show(p,'without_'+day,[r for r in sub if r['date']!=day])
