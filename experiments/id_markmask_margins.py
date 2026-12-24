"""Descriptive decomposition after seeing the joint criterion."""
from pathlib import Path
import csv

with Path(__file__).with_name('id-markmask-scores.csv').open() as f:
    data = list(csv.DictReader(f))

for kind in ('one','pair','forward'):
    rows = [r for r in data if r['design']==kind and r['date_or_omission']=='total']
    exact, = [r for r in rows if r['mask']=='exact']
    controls = [r for r in rows if r['mask'].startswith('random')]
    assert len(controls)==99
    print(kind,'at least as favorable as exact out of 99')
    for key,sign in [('false_rate',-1),('coverage',1),('precision',1)]:
        print(key,sum(float(r[key])*sign>=float(exact[key])*sign for r in controls))
