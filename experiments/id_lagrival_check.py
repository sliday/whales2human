"""Recount #2246 from #2227 nominations using strict rank counts per candidate."""
import csv
from fractions import Fraction as F
from pathlib import Path
import sys

root = Path(sys.argv[1])
here = Path(__file__).resolve().parent


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


src = {r['station_day']:r for r in read(root/'adeon-wideband-ipi-days.csv')}
prior = read(root/'id-ipiprospect-decisions.csv')
out = {(r['panel'],r['day']):r for r in read(here/'id-lagrival-decisions.csv')}
assert len(prior)==len(out)==206


def value(r,method):
    q = src[r['day']]
    if method=='rival':
        return F(q['aft_lg_nonharm_z'])
    if method=='height':
        return -F(q['aft_z_joint_h'])
    if method=='distance':
        return abs(F(q['aft_ipi_ms'])-F(src[r['near']]['bef_ipi_ms']))
    return 0


def supported(r):
    q = src[r['day']]
    return bool(r['near']) and F(q['aft_lg_nonharm_ms'])!=F(q['aft_ipi_ms'])


for r in prior:
    o = out[r['panel'],r['day']]
    assert supported(r)==bool(int(o['rankable']))
    peers = [s for s in prior if all(r[k]==s[k] for k in ('site','season','amar','panel')) and supported(s)]
    for m in ['rival','distance','height','uniform']:
        target = 0
        if supported(r):
            x = value(r,m)
            vals = [value(s,m) for s in peers]
            target = max(0,min(1,(F(len(vals),2)-sum(v<x for v in vals))/vals.count(x)))
        assert F(o[m+'_weight'])==target


for s in read(here/'id-lagrival-summary.csv'):
    a = s['subset']
    subset = [r for r in prior if r['panel']==s['panel'] and s['season'] in ('all',r['season'])
              and (a=='all' or (r['site']==a[5:])==a.startswith('only_'))]
    hits = errors = missing = 0
    for r in subset:
        if not r['near']:
            continue
        m = s['method']
        if m=='original':
            w = 1
        elif m in ('self','distinct'):
            w = int(supported(r)==(m=='distinct'))
        else:
            w = F(out[r['panel'],r['day']][m+'_weight'])
        if r['near']==r['day']:
            hits += w
        elif r['day'] in r['candidates'].split():
            errors += w
        else:
            missing += w
    assert (hits,errors,missing,len(subset)-hits-errors-missing)==tuple(
        F(s[k]) for k in ('hit','wrong','missing','holds'))
print('Verified all retention weights and summary outcomes.')
