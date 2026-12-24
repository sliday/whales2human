"""Cross-check both full refits via original #2221 routines and pcmexclusive."""
import csv
from collections import defaultdict
from pathlib import Path
import sys
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(Path(sys.argv[2]).resolve()))
from id_runoffmask import clip, day, y, block, pos, predict, direct, read

audit = read(Path(sys.argv[3]), '100207dd8d47a009dc08f90d6cf31a5f609c89acf20f3b4ced44ad2e184c1295')
folds = defaultdict(list)
with (here/'id-pcmpurge-decisions.csv').open() as f:
    for r in csv.DictReader(f):
        if r['arm']=='refit':
            folds[r['date'], r['omit'], r['k']].append(r)
checked = 0
for (date, mask, k), rows in folds.items():
    blocked = [int(r['clip']) for r in audit if r['mode']=='tied' and
               (r['status']=='optional_drop' if k=='26' else r['implicated']=='1')]
    train = (day<date) & ~np.isin(block, block[(day<date)&(y==mask)]) & ~np.isin(clip, blocked)
    q = np.array([pos[int(r['clip'])] for r in rows])
    names, scores = predict(train, q)
    pairs = defaultdict(list)
    for i, (s, r) in enumerate(zip(scores, rows)):
        a,b = names[np.argsort(-s)[:2]]
        assert a==r['first'] and b==r['second'] and abs(max(s)-float(r['top']))<1e-12
        pairs[tuple(sorted((a,b)))].append(i)
    for (a,b), idx in pairs.items():
        for i,p in zip(idx, direct(train & np.isin(y, [a,b]), q[idx])):
            r = rows[i]
            assert abs(float(r['p_prior'])-p)<1e-12
            leader = r['first']
            win = a if p<.5 else b if p>.5 else leader
            assert r['gate']==(win if win==leader and max(scores[i])>=.8 else '')
            checked += 1
assert checked==898
print('Verified', checked, 'refit decisions')
