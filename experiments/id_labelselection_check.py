"""Recount date-weighted paired losses and identify movable control rows."""
from pathlib import Path
from statistics import mean
import csv

with Path(__file__).with_name('id-labelselection-days.csv').open() as f:
    data = list(csv.DictReader(f))

for panel in ('all','plain'):
    rows = [r for r in data if r['panel']==panel]
    assert len(set(r['date'] for r in rows))==len(rows)
    matched = [r for r in rows if int(r['matched'])]
    print(panel,'dates rows positive matched-days matched-rows movable')
    print(len(rows),sum(int(r['rows']) for r in rows),sum(int(r['positive']) for r in rows),
          len(matched),sum(int(r['matched']) for r in rows),sum(int(r['changeable']) for r in rows))
    base,full,swap = [mean(float(r[key]) for r in matched) for key in ('matched_base','matched_full','swap')]
    print('matched losses',*[round(k,7) for k in (base,full,swap)])
    print('relative gain percent',round(100*(base-full)/base,3))
    for year in sorted(set(r['date'][:4] for r in rows)):
        gain = mean(float(r['base'])-float(r['full']) for r in rows if r['date'][:4]!=year)
        print('omit',year,round(gain,7))
