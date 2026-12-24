"""Conditional two-name cross-day verification."""
import csv
from collections import Counter, defaultdict
from pathlib import Path
import sys
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0,str(Path(sys.argv[2]).resolve()))
from id_runoffmask import clip, day, y, block, root, read, score, predict, direct, pos

def write(label,rows):
    with (here/f'id-marklocal-{label}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)

ref = read(root/'id-runoffmask-decisions.csv','105fc4e594842144f0b58c7ae23d0625a8ad4fc501deb0ab0f6279a58ce0059d')
lookup = {(r['date'],r['omit'],int(r['clip'])):r for r in ref}
batches = defaultdict(list)
for r in score():
    original = lookup[r['date'],r['omit'],r['clip']]
    assert all(original[k]==r[k] for k in ('actual','pair','first','rerank','base','gate','status'))
    batches[r['date'],r['omit'],r['pair']].append(r)
folds,rows = [],[]
for (d,o,pair),batch in sorted(batches.items()):
    a,b = pair.split('-')
    past = day<d
    select = past & ~np.isin(block,block[past&(y==o)]) & np.isin(y,[a,b])
    na,nb = [len(set(day[select & (y==k)])) for k in (a,b)]
    support = min(na,nb)>=2
    folds.append(dict(date=d,omit=o,pair=pair,days_a=na,days_b=nb,
                 history=sum(select),supported=int(support),requests=len(batch)))
    if support:
        names,scores = predict(select,np.array([pos[r['clip']] for r in batch]))
        assert list(names)==[a,b]
    for j,r in enumerate(batch):
        top = gap = ''
        local = ''
        if support:
            s = scores[j]
            gap = abs(s[0]-s[1])
            top = max(s)
            local = names[s.argmax()] if gap>1e-12 else ''
        z = {k:r[k] for k in ('date','omit','pair','clip','actual','status','first','rerank','base','gate')}
        z.update(supported=int(support),in_pair=int(r['actual'] in (a,b)),local=local,top=top,gap=gap,
                 threshold=local if local and top>=.8 else '',confirm=local if local==r['base'] else '')
        rows.append(z)
assert len(rows)==len(ref)==449
write('folds',folds)
write('decisions',rows)
stats = []
for mask in (False,True):
    a = [r for r in rows if (r['omit']!='none')==mask]
    groups = {'all':a,'supported':[r for r in a if r['supported']],'unsupported':[r for r in a if not r['supported']]}
    for field in ('date','actual','pair','omit'):
        for k in sorted({r[field] for r in a}):
            for drop in (False,True):
                groups[('omit_' if drop else 'only_')+field+'_'+k] = [r for r in a if (r[field]==k)!=drop and r['supported']]
    for group,sub in groups.items():
        for rule in ('first','rerank','local','base','gate','confirm','threshold'):
            control = 'gate' if rule in ('confirm','gate') else 'rerank'
            z = dict(mask=int(mask),scope=group,rule=rule,n=len(sub),in_pair=sum(r['in_pair'] for r in sub),
                     hits=sum(r[rule]==r['actual'] for r in sub),
                     refusal=sum(not r[rule] for r in sub),
                     lost=sum(r[control]==r['actual']!=r[rule] for r in sub),
                     gained=sum(r[control]!=r['actual']==r[rule] for r in sub))
            for status in ('known','natural','hidden'):
                selected = [r for r in sub if r['status']==status]
                z[status] = len(selected)
                z[status+'_errors'] = sum(bool(r[rule]) and r[rule]!=r['actual'] for r in selected)
            stats.append(z)
write('summary',stats)
