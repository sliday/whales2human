"""Exact expectations for uniform subsets of the published alert table."""
import csv
from collections import Counter, defaultdict
from math import comb
from pathlib import Path
import sys

root = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent

def read(part):
    with (root / f'id-alertruns-{part}.csv').open() as stream:
        return list(csv.DictReader(stream))

episode = {r['index']:r['gap3'] for r in read('targets')}
for omit in ('none', 'CETI23-203'):
    rows = [r for r in read('alerts') if r['group'] != omit]
    for scope in ('file','global'):
        buckets = defaultdict(list)
        for r in rows:
            buckets[r['file'] if scope=='file' else 'all'].append(r)
        exact = distinct = 0.
        seen = set()
        for subset in buckets.values():
            n = len(subset)
            k = sum(int(r['disjoint']) for r in subset)
            counts = Counter(episode[r['target']] for r in subset if r['target'])
            assert seen.isdisjoint(counts)
            seen.update(counts)
            exact += sum(counts.values()) * k / n
            distinct += sum(1-comb(n-m,k)/comb(n,k) for m in counts.values())
        print(omit,scope,f'{exact:.3f}',f'{distinct:.3f}')
