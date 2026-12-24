"""Recompute early corrections with scipy and recount all residual bands."""
from pathlib import Path
import csv
from scipy.stats import theilslopes
import numpy as np


def read(key):
    with Path(__file__).with_name(f'id-weakclock-{key}.csv').open() as f:
        return list(csv.DictReader(f))


early = read('early')
rows = read('residuals')
for r in read('calibration'):
    pairs = [p for p in early if p['stamp']==r['stamp']]
    slopes = theilslopes([int(p['residual']) for p in pairs],[int(p['query'])/48000 for p in pairs],method='joint')
    assert np.allclose([slopes.slope,slopes.intercept],[float(r[k]) for k in ('slope','intercept')])
    for s in rows:
        if s['clock']=='linear' and s['stamp']==r['stamp']:
            assert round(slopes.slope*int(s['query'])/48000+slopes.intercept)==int(s['correction'])
for c in read('counts'):
    subset = [r for r in rows if r['stamp'].startswith(c['date']) and r['clock']==c['clock']
              and (c['mode']=='all' or int(r['below'])) and
              (c['scope']=='total' or ((c['scope']=='file')==(r['stamp']==c['key'])))]
    for key,width in [('central',144),('wide',1440)]:
        assert sum(abs(int(r['weak'])-int(c['shift'])*48)<=width for r in subset)==int(c[key])
print('All sample corrections and bands verified')
