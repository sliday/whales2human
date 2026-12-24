"""Diagnostic oracle quotas and original false issues by absent name."""
from collections import defaultdict
from contextlib import redirect_stdout
import io
from itertools import combinations
from pathlib import Path
import runpy

with redirect_stdout(io.StringIO()):
    g = runpy.run_path(str(Path(__file__).with_name('id_partialpair.py')))
rows = g['rows']
by_day = defaultdict(list)
for a,b in g['pairs']:
    by_day[rows[a]['day']].append((a,b))

out = []
for d,tests in sorted(by_day.items()):
    bank = g['reference'](d,'all')
    for roster in combinations(sorted(bank),3):
        refs = {k:bank[k] for k in roster}
        for n in range(3):
            subset = [p for p in tests if sum(rows[i]['label'] in refs for i in p)==n]
            if subset:
                out.extend(g['decisions']('stratified',d,refs,subset))
assert len(out)==24*10*5
g['summarize']('stratified',out)
print('original missing name, count, expected false in order',*g['methods'])
primary = [r for r in g['data'] if r['known']==1 and r['panel']=='all']
for name in sorted({r['label'] for r in rows.values()}):
    sub = [r for r in primary if name in (r['label_a'],r['label_b'])
           and name not in r['roster'].split('+')]
    print(name,len(sub)//5,*(float(sum(r['false'] for r in sub if r['method']==k))
                             for k in g['methods']))
