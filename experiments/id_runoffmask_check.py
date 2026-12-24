"""Recheck purged training, binary scores, gates and matched budgets."""
from collections import defaultdict
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from id_runoff_check import features, table, check, blocks

folds = defaultdict(list)
for r in table('id-runoffmask-decisions'):
    folds[r['date'],r['omit']].append(r)
assert len(folds)==20
for (date,omit),rows in folds.items():
    pairs = defaultdict(list)
    for r in rows:
        pairs[r['pair']].append(dict(r,unrestricted=r['rerank']))
        assert r['gate']==(r['first'] if r['base']==r['rerank'] else '')
    for pair,batch in pairs.items():
        names = pair.split('-')
        assert omit not in names
        train = [r for c,r in features.items() if r['day']<date and r['label'] in names
                 and not any(features[j]['label']==omit for j in blocks[c])]
        check(train,batch,'p_prior',names)
    n = sum(bool(r['gate']) for r in rows)
    for key in ('top','gap'):
        selected = [r for r in rows if r['gate_'+key]]
        assert n==len(selected)
        assert all(r['base']==r['gate_'+key] for r in selected)
        assert all(float(a[key])>float(b[key]) for a in selected
                   for b in rows if b['base'] and b not in selected)
print('All 20 chronological folds verified')
