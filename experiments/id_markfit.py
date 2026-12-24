"""Refit #2221 with historical unique detection sets only."""
import csv
from collections import Counter, defaultdict
from pathlib import Path
import sys
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0,str(Path(sys.argv[2]).resolve()))
from id_runoffmask import clip, day, y, block, root, read, score, predict, direct, pos

def write(label,rows):
    with (here/f'id-markfit-{label}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)

marks = read(Path(sys.argv[3]),'b549866f27807613b126f7af78eb258afbb83232ff4ac841ba0be1724c1f34da')
sets = defaultdict(set)
for m in marks:
    sets[int(m['clip'])].add(m['samples'])
assert set(sets)==set(clip)
unique = np.array([len(sets[c])==1 for c in clip])
assert unique.sum()==167
published = read(root/'id-runoffmask-decisions.csv','105fc4e594842144f0b58c7ae23d0625a8ad4fc501deb0ab0f6279a58ce0059d')
key = lambda r:(r['date'], r['omit'], int(r['clip']))
old = {key(r):r for r in published}
batch = defaultdict(list)
for r in score():
    ref = old[key(r)]
    assert all(r[k]==ref[k] for k in ('actual','status','first','base','rerank','gate'))
    assert abs(r['p_prior']-float(ref['p_prior']))<1e-8
    batch[r['date'],r['omit']].append(r)

history,rows = [],[]
rules = ('first','rerank','base','gate')
for (d,o),queries in sorted(batch.items()):
    past = day<d
    prior = past & ~np.isin(block,block[past & (y==o)])
    fit = prior & unique
    names = set(y[fit])
    valid = len(names)>=2 and any(len(set(day[fit & (y==name)]))>=2 for name in names)
    for name in sorted(set(y)):
        a,b = prior & (y==name),fit & (y==name)
        history.append(dict(date=d,omit=o,idn=name,valid=int(valid),old=int(a.sum()),kept=int(b.sum()),
                            old_days=len(set(day[a])),kept_days=len(set(day[b])),
                            old_components=len(set(block[a])),kept_components=len(set(block[b]))))
    q = np.array([pos[r['clip']] for r in queries])
    if valid:
        roster,scores = predict(fit,q)
        assert set(roster)==names
    pairs = defaultdict(list)
    out = []
    for j,r in enumerate(queries):
        actual = r['actual']
        status = 'lost' if r['status']=='known' and actual not in names else r['status']
        z = dict(date=d,omit=o,clip=r['clip'],actual=actual,prior=r['status'],status=status,
                 unique=int(unique[q[j]]),valid=int(valid),top='',first='',rerank='',base='',gate='')
        z.update({'old_'+rule:r[rule] for rule in rules})
        if valid:
            s = scores[j]
            i,k = np.argsort(-s,kind='stable')[:2]
            assert s[i]>s[k]
            first = roster[i]
            pairs[tuple(sorted([first,roster[k]]))].append(j)
            z.update(top=s[i],first=first,base=first if s[i]>=.8 else '')
        out.append(z)
    for pair,indices in pairs.items():
        probs = direct(fit & np.isin(y,pair),q[indices])
        for j,p in zip(indices,probs):
            z = out[j]
            z['rerank'] = pair[1] if p>.5 else pair[0] if p<.5 else z['first']
            z['gate'] = z['base'] if z['rerank']==z['first'] else ''
    rows.extend(out)
assert len(rows)==len(old)==449
write('history',history)
write('decisions',rows)
stats = []
for masked in (False,True):
    for unique_only in (False,True):
        a = [r for r in rows if (r['omit']!='none')==masked and (not unique_only or r['unique'])]
        subsets = {'all':a}
        for field in ('date','actual','omit'):
            for k in sorted({r[field] for r in a}):
                for drop in (False,True):
                    subsets[('omit_' if drop else 'only_')+field+'_'+k] = [r for r in a if (r[field]==k)!=drop]
        for tag,sub in subsets.items():
            for rule in rules:
                z = dict(mask=int(masked),unique=int(unique_only),scope=tag,rule=rule,n=len(sub))
                for status in ('known','natural','hidden','lost'):
                    z[status] = sum(r['status']==status for r in sub)
                for prefix in ('old_',''):
                    k = prefix+rule
                    z[prefix+'hits'] = sum(r[k]==r['actual'] for r in sub)
                    z[prefix+'refuse'] = sum(not r[k] for r in sub)
                    for status in ('known','natural','hidden','lost'):
                        z[prefix+'wrong_'+status] = sum(r['status']==status and bool(r[k]) and r[k]!=r['actual'] for r in sub)
                z['lost_hits'] = sum(r['old_'+rule]==r['actual']!=r[rule] for r in sub)
                z['gained'] = sum(r['old_'+rule]!=r['actual']==r[rule] for r in sub)
                z['delta'] = z['hits']-z['old_hits']
                z['changes'] = sum(r['old_'+rule]!=r[rule] for r in sub)
                stats.append(z)
write('summary',stats)
