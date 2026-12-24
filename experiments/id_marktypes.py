"""Cross-day and cross-type support without any acoustic scores."""
from collections import defaultdict
import csv
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
path = Path(sys.argv[1])
if sha256(path.read_bytes()).hexdigest()!='dbe3011b5e224c104ddaaa1324dd84aca2517f3603f622fc2b557a4d13799c29':
    raise ValueError(path)
with path.open() as f:
    data = list(csv.DictReader(f))
results = []
for stage in ('all','unshared','singleton','unique'):
    cells = defaultdict(set)
    for r in data:
        if r['stage']==stage and int(r['n'])>0:
            cells[r['label']].add((r['date'],r['kind']))
    assert len(cells)==5
    for a,b in combinations(sorted(cells),2):
        overlap = sorted(cells[a]&cells[b])
        days = {d for d,t in cells[a]}&{d for d,t in cells[b]}
        options = sorted((end,start,x,y) for start,x in overlap for end,y in overlap if start<end and x!=y)
        results.append(dict(stage=stage,a=a,b=b,common_days=len(days),same_type_days=len({d for d,k in overlap}),
                            jointly_observed='|'.join(d+' '+k for d,k in overlap),
                            cross_type_trials=len(options),selected=' '.join(options[0]) if options else ''))
    group = [r for r in results if r['stage']==stage]
    print(stage,'pairs sharing multiple dates',sum(r['common_days']>1 for r in group),
          'with shared type each day',sum(r['same_type_days']>1 for r in group),
          'with type change',sum(bool(r['cross_type_trials']) for r in group))
with (here/'id-marktypes-pairs.csv').open('w',newline='') as f:
    w = csv.DictWriter(f, fieldnames=results[0],lineterminator='\n')
    w.writeheader()
    w.writerows(results)

# Post hoc trace of the sole unfiltered bridge to its shared window.
anchors = Path(sys.argv[2])
if sha256(anchors.read_bytes()).hexdigest()!='5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69':
    raise ValueError(anchors)
with anchors.open() as f:
    marks = list(csv.DictReader(f))
with (here/'id-pooledlag-features.csv').open() as f:
    clips = {r['clip']:r for r in csv.DictReader(f)}
bridge = [i for i,r in clips.items() if (r['day'],r['label'],r['type'])==('2005-02-03','5561','5R2')]
assert bridge==['251']
windows = {r['window'] for r in marks if r['clip'] in bridge}
for v in sorted(windows):
    linked = [(r['clip'],r['mark'],clips[r['clip']]['label']) for r in marks if r['window']==v]
    if len(linked)>1:
        print('shared window, clip/mark/label',v,linked)
