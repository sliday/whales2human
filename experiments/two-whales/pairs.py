"""Post hoc: every pair of named whales inside one unit (plan.md, section 17F). Usage: pairs.py CSV"""
import collections, itertools, math, sys
import numpy as np
import core

rows = core.read(sys.argv[1])
count, unit = collections.Counter(), collections.defaultdict(set)
for r in rows:
    if r['IDN'].isdigit() and r['IDN'] != '0':
        count[r['IDN'], r['day']] += 1
        unit[r['IDN']].add(r['Unit'])
blocks = collections.Counter(w for (w, _), n in count.items() if n >= core.MIN_BLOCK)
whales = sorted(w for w, n in blocks.items() if n >= 5)
for w in whales:
    print(w, 'unit', *unit[w], ' codas', sum(n for (x, _), n in count.items() if x == w), ' blocks of 3 or more', blocks[w])
found = []
print('pair        unit  codas  dates  shared  S       p')
for a, b in itertools.combinations(whales, 2):
    if len(unit[a]) != 1 or unit[a] != unit[b]:
        continue
    two = core.pair_rows(rows, a, b)
    names, block = core.blocks_of(two)
    real, pairs, single, _ = core.design(names, a)
    V = core.votes(np.array([core.vector(r['ici']) for r in two]), np.array([r['day'] for r in two]), block, len(names))
    s = core.scores(V, block, real)[0]
    n = 2 ** len(pairs) * math.comb(len(single), int(real[single].sum()))
    if n <= 50000:
        null = core.scores(V, block, core.every(names, first=a))
        p = np.nanmean(null >= s - core.EPS)
    else:
        null = core.scores(V, block, core.some(names, 20000, np.random.default_rng(0), first=a))
        p = (1 + (null >= s - core.EPS).sum()) / 20001
    found.append((a, b, s))
    print(f"{a} {b}   {''.join(unit[a])}   {len(two):5d}  {len(set(r['day'] for r in two)):4d}  {len(pairs):5d}   {s:.3f}   {p:.5f}", flush=True)
for label, pick in (('with 5722', True), ('without 5722', False)):
    v = [s for a, b, s in found if (core.A in (a, b)) == pick]
    print(f'{label}: {len(v)} pairs, median S {np.median(v):.3f}, from {min(v):.3f} to {max(v):.3f}')
