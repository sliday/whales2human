"""Reconcile per-query thresholds, paired edges and matched workloads."""
import csv
from fractions import Fraction as F
from pathlib import Path
import sys


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


here = Path(__file__).parent
root = Path(sys.argv[1])
raw = {r['row']:r for r in read(root/'spacing.csv')}
out = {r['a']:r for r in read(here/'id-spacingtransfer-decisions.csv')}
ref = read(root/'id-echoretrieve-decisions.csv')
rows = read(here/'id-spacingtransfer-summary.csv')
for r in ref:
    k = r['a']
    v = out[k]
    q = raw[k]
    if not q['spacing_ms']:
        assert v['keep']=='0'
        continue
    assert (abs(F(q['first_ms'])-F(q['second_ms']))<=F(53,1000))==bool(int(v['keep']))
    ds = [abs(F(raw[t]['spacing_ms'])-F(q['spacing_ms'])) for t in r['partners'].split('|')
          if raw[t]['spacing_ms']]
    assert sorted(ds)==sorted(map(F,v['differences'].split()))
    assert v['correct']==r['correct'] and v['wrong']==r['wrong'] and v['masked']==r['false_masked']
    assert float(v['tight'])==sum(d<=F(3,20) for d in ds)/(len(ds) or 1)
checked = 0
for row in rows:
    if row['rule']!='click' or row['split']!='total':
        continue
    group = [r for r in out.values() if r['gap'] and not (int(row['clean']) and int(r['overlap']))]
    if row['panel']=='primary':
        group = [r for r in group if int(r['primary'])]
    elif row['panel']=='paired':
        group = [r for r in group if int(r['edges'])]
    elif row['panel']!='measured':
        group = [r for r in group if r['state']==row['panel']]
    if row['mode']=='issued':
        group = [r for r in group if int(r['correct']) or int(r['wrong'])]
    elif row['mode']=='masked':
        group = [r for r in group if int(r['masked'])]
    assert len(group)==int(row['n'])
    tally = dict.fromkeys(('correct','wrong','tight','masked'),0)
    for date in set(r['day'] for r in group):
        d = sorted((r for r in group if r['day']==date),key=lambda r:-int(r['clicks']))
        n = sum(int(r['keep']) for r in d)
        for v in d[:n]:
            tied = [r for r in d if r['clicks']==v['clicks']]
            for key in tally:
                tally[key] += sum(float(r[key]) for r in tied)/len(tied)
    assert all(abs(v-float(row[k]))<1e-10 for k,v in tally.items())
    checked += 1
print(len(out),'queries and',checked,'matched click panels checked')
