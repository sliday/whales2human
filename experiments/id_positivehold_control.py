"""Remove all pairs involving the target, preserving every reference."""
import csv
from pathlib import Path
import runpy

here = Path(__file__).resolve().parent
src = runpy.run_path(str(here/'id_positivehold.py'))
y,day = src['y'],src['day']
eligible = set()
lost = []
for d,omit,q,train,counts in src['src']['folds']():
    for target in sorted(counts):
        names = y[train & (y!=target)]
        dates = day[train & (y!=target)]
        pairs = {a==b for i,(a,t) in enumerate(zip(names,dates))
                 for b,u in zip(names[:i],dates[:i]) if t!=u}
        if pairs=={False,True}:
            eligible.add((d,omit,target))
        else:
            lost.append((d,omit,target))
print('supported',len(eligible),'unsupported',lost)
if lost:
    raise ValueError('Reconcile unmatched primary folds before comparison')
with (here/'id-positivehold-decisions.csv').open() as f:
    original = list(csv.DictReader(f))
old = list(src['trials']())
assert [{k:str(v) for k,v in r.items()} for r in old]==original
new = list(src['trials'](drop_negatives=True))
assert len(old)==len(new)
for a,b in zip(old,new):
    for k in ('date','omit','target','clip','block','label','base','base_score'):
        assert a[k]==b[k]
src['write'](new,here/'id-positivehold-control.csv')
src['report'](new)
print('target policy original_lost recovered_from_lost retained_hits_lost other_gains')
for target in ['primary','5560','5561','5727','5703']:
    paired = [(a,b) for a,b in zip(old,new) if a['label']==a['target']
              and (a['label']!='5703' if target=='primary' else a['label']==target)]
    for method in ('fixed','matched'):
        prior_loss = [(a,b) for a,b in paired if a['base']==a['label']!=a[method]]
        print(target,method,len(prior_loss),sum(b[method]==b['label'] for a,b in prior_loss),
              sum(a[method]==a['label']!=b[method] for a,b in paired),
              sum(a['base']!=a['label'] and a[method]!=a['label']==b[method] for a,b in paired))
