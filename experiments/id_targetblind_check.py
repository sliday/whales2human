"""Cross-check each original four-score vector against #2210 winning scores."""
from collections import defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
path = Path(sys.argv[1])
if sha256(path.read_bytes()).hexdigest()!='47e041307cf5a8d831a2adfed0ddcedf403b55e37cf2c32179edbd07de32d0c3':
    raise ValueError(path)
with path.open() as f:
    ref = {(r['clip'],r['omit'],r['target']):r for r in csv.DictReader(f)}
by_trial = defaultdict(list)
with (here/'id-targetblind-probes.csv').open() as f:
    for r in csv.DictReader(f):
        if r['purge']=='0':
            by_trial[r['clip'],r['omit']].append(r)
checked = set()
for (clip,omit),rows in by_trial.items():
    assert len(rows)==4
    for target in [r['candidate'] for r in rows]:
        key = clip,omit,target
        winner = max(rows,key=lambda r:float(r['fit_'+target]))
        assert winner['candidate']==ref[key]['winner']
        assert abs(float(winner['fit_'+target])-float(ref[key]['score']))<1e-12
        checked.add(key)
assert len(checked)==len(ref)==2332
print(len(checked),'winning labels and scores verified')
