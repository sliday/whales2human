"""Audit the calibration CSV and compare with two post hoc score controls."""
from collections import defaultdict
import csv
from math import fsum, inf, nextafter
from pathlib import Path

here = Path(__file__).resolve().parent


def read(name):
    with (here/f'id-priorcut-{name}.csv').open() as f:
        return list(csv.DictReader(f))


data = read('decisions')
history = defaultdict(list)
for r in read('history'):
    assert r['past']<r['date'] and r['actual']!=r['omit']
    history[r['date'],r['omit']].append(r)

# Rebuild the boundary from descending scores and accumulated block mass.
for r in data:
    h = history[r['date'],r['omit']]
    blocks = {g['block'] for g in h}
    ready = len(blocks)>=10 and all(len({g[k] for g in h})>=2 for k in ('past','actual'))
    assert ready==bool(int(r['supported']))
    for b in blocks:
        assert abs(fsum(float(g['weight']) for g in h if g['block']==b)-1)<1e-12
    cutoff = .8
    if ready:
        mass = 0.
        for g in sorted(h,key=lambda a:float(a['score']),reverse=True):
            mass += float(g['weight'])
            if mass>len(blocks)/10+1e-12:
                cutoff = max(.8,nextafter(float(g['score']),inf))
                break
    assert cutoff==float(r['cut'])
    assert bool(r['fixed'])==(float(r['score'])>=.8)
    assert r['prior']==(r['fixed'] if float(r['score'])>=cutoff else '')


def report(scope,sample):
    for name in ('fixed','prior','strict','matched'):
        uses = [r[name] for r in sample]
        def count(status):
            return sum(r[name] for r in sample if r['status']==status)
        hit = sum(r[name] for r in sample if r['winner']==r['actual'])
        print(scope,name,sum(uses),count('hidden'),count('natural'),hit,count('known')-hit)


print('schedule model issues hidden natural hits wrong')
for group in ('primary','schedule','natural'):
    sample = [dict(r) for r in data if (r['omit']=='none')==(group=='natural')
              and (group!='primary' or r['supported']=='1')]
    budget = sum(bool(r['prior']) for r in sample)
    scores = sorted(float(r['score']) for r in sample if r['fixed'])
    cutoff = scores[-budget] if budget else inf
    share = (budget-sum(v>cutoff for v in scores))/scores.count(cutoff) if budget else 0
    print(group,'global cutoff',cutoff,'fraction',share)
    for r in sample:
        v = float(r['score'])
        r.update(winner=r['fixed'],fixed=int(bool(r['fixed'])),prior=int(bool(r['prior'])),
                 strict=int(v>=.9),matched=share if v==cutoff else int(v>cutoff))
    report(group,sample)
    if group=='primary':
        for k in sorted({r['omit'] for r in sample}):
            report(k,[r for r in sample if r['omit']==k])
