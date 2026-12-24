"""Recount primary losses and omissions from per-query files, standard library."""
from csv import DictReader
from pathlib import Path
from statistics import mean

for ch in (1,2):
    with Path(__file__).with_name(f'id-bearingpool-ch{ch}.csv').open() as f:
        rows = list(DictReader(f))
    assert len({r['line'] for r in rows})==len(rows)==111
    for subset in (rows,[r for r in rows if r['lag_line']!=r['level_line']]):
        ids = sorted({r['cluster'] for r in subset})
        def loss(key, omit=None):
            return mean(mean(float(r[key]) for r in subset if r['cluster']==k)
                        for k in ids if k!=omit)
        def gain(k=None):
            return round(100*(1-loss('lag',k)/loss('single',k)),3)
        print(ch,len(subset),len(ids),'gain %',gain(),'omissions',*[gain(k) for k in ids])
        print('single lag recent level profile random cap')
        print(*[round(loss(k),6) for k in 'single lag recent level profile random cap'.split()])
