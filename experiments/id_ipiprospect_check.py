"""Recompute #2227 pools by calendar day and review linkage independently."""
from collections import defaultdict
import csv
from decimal import Decimal
from pathlib import Path
import sys

with (Path(sys.argv[1])/'adeon-wideband-ipi-days.csv').open() as f:
    data = list(csv.DictReader(f))
with (Path(__file__).parent/'id-ipiprospect-decisions.csv').open() as f:
    out = list(csv.DictReader(f))
for panel in ('nondev','untouched'):
    pool = [r for r in data if r['split'].startswith('BLIND') and
            (panel=='nondev' or r['split'].endswith('UNTOUCHED'))]
    eligible = {r['station_day']:r for r in pool if Decimal(r['aft_z_joint_h'] or '0')>=Decimal('4.5')}
    rows = [r for r in out if r['panel']==panel]
    assert set(eligible)==set(r['day'] for r in rows) and len(eligible)==len(rows)
    groups = defaultdict(list)
    for r in rows:
        day = r['day']
        q = eligible[day]
        groups[r['amar']].append(r)
        refs = {s['station_day']:s for s in pool if s['amar']==r['amar'] and s['date']<=q['date']
                and Decimal(s['bef_z_joint_h'] or '0')>=Decimal('4.5')}
        assert set(refs)==set(r['candidates'].split())
        assert (day in refs)==bool(int(r['present']))
        for key in ('','ref_'):
            distances = sorted((abs(Decimal(q['aft_ipi_ms'])-Decimal(x['bef_ipi_ms'])),d)
                               for d,x in refs.items() if not key or d in eligible)
            assert len(distances)==int(r[key+'n'])
            valid = [item for item in distances if item[0]<=Decimal('0.25')]
            assert len(valid)==int(r[key+'inside'])
            assert r[key+'single']==(valid[0][1] if len(valid)==1 else '')
            assert r[key+'near']==(valid[0][1] if valid and (len(valid)==1 or valid[1][0]>valid[0][0]) else '')
            if distances:
                best = [d for v,d in distances if v==distances[0][0]]
                assert float(r[key+'credit'])==int(day in best)/len(best)
    for g in groups.values():
        for rule in ('single','near'):
            n = sum(bool(r[rule]) for r in g)
            for k in ('_time','_random'):
                assert abs(sum(float(r[rule+k]) for r in g)-n)<1e-10
            assert all(float(a['lag'])<=float(b['lag']) for a in g if float(a[rule+'_time'])>0
                       for b in g if b['lag'] and float(b[rule+'_time'])<1)
    print(panel,len(rows),'queries and',len(groups),'AMAR budgets verified')
