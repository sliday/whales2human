"""Recompute gate contrasts from the saved numerical scores."""
from collections import defaultdict
from pathlib import Path
import csv

groups = defaultdict(dict)
with Path(__file__).with_name('id-pcm207signal-decisions.csv').open() as f:
    for r in csv.DictReader(f):
        p = float(r['p_prior'])
        leader = r['first']
        winner = (max if p>.5 else min)(leader,r['second']) if p!=.5 else leader
        gate = leader if float(r['top'])>=.8 and winner==leader else ''
        assert gate==r['gate']
        groups[(r['bg'],r['keep200'],r['donor'],r['clip'])][r['group']] = gate
assert len(groups)==8*104
changes = defaultdict(list)
for (bg,keep,c,q),g in groups.items():
    assert len(g)==5 and g['lag']==g['drop'] and g['bins']==g['both']
    if q in ('213','219'):
        assert g['lag']=='5560' and not g['bins']
    if g['drop']!=g['bins']:
        changes[bg,keep,c].append(q+('+' if g['bins'] else '-'))
for key,values in changes.items():
    print(*key,*values)
