"""Cross-check cutoff weights using pairwise ranks and stored gain values."""
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
import csv
import sys

here = Path(__file__).parent.resolve()


def read(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def key(r):
    return r.get('panel','S07'),r['day'],r.get('recording',r.get('file',r.get('component'))),r['second']


weights = {key(r):r for r in read(here/'id-splitagreement-weights.csv')}
blocks = defaultdict(list)
rows = {}
for path in sys.argv[1:]:
    for r in read(path):
        k = key(r)
        rows[k,r['method']] = r
        if r['method']=='lag':
            blocks[k[:2] if k[0]=='S07' else k[:3]].append(k)
for block,keys in blocks.items():
    def agreed(k):
        a,b = [rows[k,m]['paired_rank'] for m in ['lag','log_rms']]
        return int(bool(a and a==b))
    budget = sum(map(agreed,keys))
    for k in keys:
        assert agreed(k)==int(weights[k]['agree'])
    for m in ('lag','log_rms'):
        g = {k:float(rows[k,m]['gain']) for k in keys if rows[k,m]['paired_rank']}
        for k in keys:
            expected = 0
            if k in g:
                free = budget-sum(v>g[k] for v in g.values())
                expected = max(0,min(1,Fraction(free,sum(v==g[k] for v in g.values()))))
            assert Fraction(weights[k][m])==expected
print('Verified',len(weights),'seconds and',len(blocks),'blocks.')
