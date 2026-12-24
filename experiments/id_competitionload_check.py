"""Audit roster purges, overlapping original folds and deletion order."""
from collections import defaultdict, Counter
import csv
from pathlib import Path
import sys

here = Path(__file__).parent
root = Path(sys.argv[1])


def table(path):
    with path.open() as f:
        return list(csv.DictReader(f))


prior = {(r['date'],r['omit'],r['clip']):r for r in table(root/'id-runoffmask-decisions.csv')}
features = table(here/'id-pooledlag-features.csv')
blocks = {r['clip']:{r['clip']} for r in features}
for r in table(root/'id-pcmfolds-edges.csv'):
    union = blocks[r['a']]|blocks[r['b']]
    for c in union:
        blocks[c] = union
results = table(here/'id-competitionload-decisions.csv')
groups = defaultdict(list)
checks = Counter()
for r in results:
    date,k,c = r['date'],r['deleted'],r['clip']
    assert k!=r['actual'] and k!=r['omit']
    drop = set()
    for f in features:
        if f['label'] in (k,r['omit']):
            drop |= blocks[f['clip']]
    expected = {f['clip'] for f in features if f['day']<date and f['clip'] not in drop}
    assert set(r['gallery'].split())==expected
    for stage in ('base','listed','purged','refit'):
        assert r[stage+'_call']==(r[stage+'_w'] if float(r[stage+'_top'])>=.8 else '')
        assert r[stage+'_replace']==(r[stage+'_pair'] if r[stage+'_call'] else '')
    if r['role']!='winner':
        assert r['listed_w']==r['base_w'] and r['listed_call']==r['base_call']
        checks['surviving'] += 1
    if r['omit']=='none' and (date,k,c) in prior:
        o = prior[date,k,c]
        assert o['first']==r['refit_w'] and o['replace']==r['refit_replace']
        assert abs(float(o['top'])-float(r['refit_top']))<1e-12
        checks['prior_matches'] += 1
    groups[date,r['gallery'],c].append(r)
for group in groups.values():
    if len(group)>1:
        assert len({tuple(v for k,v in r.items() if k.startswith('refit_')) for r in group})==1
        checks['repeated_trials'] += len(group)-1
print(len(results),'deletions',sorted(checks.items()))
for masked in (False,True):
    selected = [r for r in results if (r['omit']!='none')==masked and r['role']!='winner']
    for src,dst in [('base','refit'),('purged','refit')]:
        switched = [r for r in selected if not r[src+'_call'] and r[dst+'_call'] and r[dst+'_call']!=r['actual']]
        print(masked,src,dst,'holds to errors',len(switched),'same winner',
              sum(r[src+'_w']==r[dst+'_w'] for r in switched),'clips',len({r['clip'] for r in switched}))
