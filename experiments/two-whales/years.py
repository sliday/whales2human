"""Post hoc: the published pair with neighbours from other calendar years only (plan.md, section 17G). Usage: years.py CSV"""
import collections, sys
import numpy as np
import core

rows = core.read(sys.argv[1])
two = core.pair_rows(rows)
names, block = core.blocks_of(two)
real, _, _, year = core.design(names)
y = real[block]
V = core.votes(np.array([core.vector(r['ici']) for r in two]), year[block], block, len(names))
ok = (V @ real > core.K / 2) == y
for i, (w, d) in enumerate(names):
    print(w, d, f'{(block == i).sum():4d}  {ok[block == i].mean():.3f}')
for w, v in ((core.A, 1), (core.B, 0)):
    print(f'{w}: {ok[y == v].sum()} of {(y == v).sum()} codas right')
s = core.scores(V, block, real)[0]
print(f'score {s:.4f}, share of codas right {ok.mean():.4f}')
for inside in (False, True):
    null = core.scores(V, block, core.every(names, inside))
    print(f"p{'_year' if inside else ''} {(null >= s - core.EPS).sum()}/{len(null)}")
print('\nWhale 5722 by coda type: right with other dates allowed, right with other years only')
W = core.votes(np.array([core.vector(r['ici']) for r in two]), np.array([r['day'] for r in two]), block, len(names))
ok2 = (W @ real > core.K / 2) == y
kind = np.array([r['CodaType'] for r in two])
for t, n in collections.Counter(kind[y == 1]).most_common():
    m = (y == 1) & (kind == t)
    per = collections.Counter(two[i]['day'] for i in np.where(m)[0])
    print(f'{t:8s} {n:4d}  {ok2[m].sum():4d}  {ok[m].sum():4d}   dates {dict(per)}')
