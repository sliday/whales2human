"""Cross-check exact null with exhaustive disjoint bit positions for two clips."""
from collections import Counter,defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import csv


@lru_cache(None)
def direct(a,b,mask):
    total = alt = nested = any_hit = 0
    slots = set(range(13))
    for aa in combinations(slots,a):
        x = sum(1<<j for j in aa)
        for bb in combinations(slots-set(aa),b):
            y = sum(1<<j for j in bb)
            z = (x & y>>1 & x>>2 & y>>3 | y & x>>1 & y>>2 & x>>3) & mask
            w = (x & y>>1 & y>>2 & x>>3 | y & x>>1 & x>>2 & y>>3) & mask
            alt += bool(z)
            nested += bool(w)
            any_hit += bool(z or w)
            total += 1
    return tuple(Fraction(v,total) for v in (alt,nested,any_hit))


here = Path(__file__).parent
by = defaultdict(list)
with (here/'id-interleavepool-windows.csv').open() as f:
    for r in csv.DictReader(f):
        by[r['component']].append(r)
checked = 0
with (here/'id-interleavepool-components.csv').open() as f:
    for r in csv.DictReader(f):
        if r['pool']=='0':
            assert Fraction(r['null_either'])==0
            continue
        ww = by[r['component']]
        seq = ww[0]['clips'].split()[:3]+[w['clips'].split()[-1] for w in ww]
        a,b = sorted(n for i,n in Counter(seq).items() if i!='-' and n>=2)
        mask = sum(1<<int(w['start']) for w in ww if r['mode']=='all' or int(w['short']))
        assert direct(a,b,mask)==tuple(Fraction(r[k]) for k in ('null_alt','null_nested','null_either'))
        checked += 1
print(checked,'nontrivial component scans verified')
