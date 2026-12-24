"""Recount date-balanced rates, pairing budgets and sensitivity to each day."""
import csv
from pathlib import Path
from statistics import mean

with Path(__file__).with_name('id-protocolshift-days.csv').open() as f:
    rows = list(csv.DictReader(f))

for panel in sorted(set(r['panel'] for r in rows)):
    p = [r for r in rows if r['panel']==panel]
    assert len({r['day'] for r in p})==len(p)
    print(panel,len(p),sum(int(r['files']) for r in p),sum(int(r['pairs']) for r in p))
    print('PA PC PP medPA medPC medPP samePA samePC')
    print(*[round(mean(float(r[k]) for r in p),6)
            for k in 'PA PC PP medPA medPC medPP samePA samePC'.split()])
    leave = [mean(float(r['PA']) for r in p if r!=drop) for drop in p]
    print('omit PA min max',round(min(leave),6),round(max(leave),6))
