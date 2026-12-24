"""Recount masks and enrolled errors independently from exported rows."""
from collections import Counter
from pathlib import Path
import csv
import sys

here = Path(__file__).resolve().parent

def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))

target = {r[key] for r in read(Path(sys.argv[1]))
          if r['limit']=='0' and int(r['low'])>0 for key in ('i','j')}
assert len(target)==26
rows = {r['clip']:(r['day'],r['label']) for r in read(here/'id-pooledlag-features.csv')}
blocks = {c:{c} for c in rows}
for edge in read(Path(sys.argv[2])):
    merged = blocks[edge['a']] | blocks[edge['b']]
    for c in merged:
        blocks[c] = merged
def status(c):
    if len(blocks[c])==1:
        return 'singleton'
    return 'mixed' if len({rows[v][1] for v in blocks[c]})>1 else 'pure'

draws = read(here/'id-pcmplacebo-draws.csv')
for name in ['cell','component']:
    def counts(mask):
        return Counter((rows[c],status(c) if name=='component' else '') for c in mask)
    masks = set()
    wrong = Counter()
    both = 0
    overlap = []
    cases = Counter()
    for r in draws:
        if r['strategy']!=name:
            continue
        drop = frozenset(r['removed'].split())
        assert counts(drop)==counts(target)
        masks.add(drop)
        overlap.append(len(drop & target))
        errors = set(r['errors'].split())
        assert len(errors)==int(r['wrong'])
        wrong[len(errors)] += 1
        cases.update(errors)
        both += {'213','219'}<=errors
    assert sum(wrong.values())==199
    print(name,len(masks),sorted(wrong.items()),sum(n for v,n in wrong.items() if v>=2),
          both,min(overlap),max(overlap),sorted(cases.items()))
