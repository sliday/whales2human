"""Reweight daily hit counts explicitly, keeping one third per sheet."""
from collections import Counter
import csv
from pathlib import Path
from math import fsum

with Path(__file__).with_name('id-remotetransfer-days.csv').open() as f:
    data = list(csv.DictReader(f))

for panel in sorted(set(r['panel'] for r in data)):
    rows = [r for r in data if r['panel']==panel]
    counts = Counter(r['sheet'] for r in rows)
    assert set(counts)=={'A','R','F&U'}
    assert len({(r['sheet'],r['date']) for r in rows})==len(rows)
    def score(metric):
        return fsum(float(r[metric])/(3*counts[r['sheet']]*int(r['n'])) for r in rows)
    print(panel,sum(int(r['n']) for r in rows),'days A F&U R',*[counts[k] for k in sorted(counts)],
          'profile median',*[round(score(k),6) for k in ('profile','median')])
