"""Recompute support via sorted-neighbor gaps and earliest enrolment dates."""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import sys
import wave

here = Path(__file__).parent


def read(path):
    with open(path) as f:
        return list(csv.DictReader(f))


meta = {r['clip']:r for r in read(here/'id-pooledlag-features.csv')}
data = read(sys.argv[2])
freq = Counter(r['window'] for r in data)
first = {r['label']:min(x['day'] for x in meta.values() if x['label']==r['label']) for r in meta.values()}
spans = defaultdict(dict)
marks = defaultdict(list)
for r in data:
    c,i = r['component'],r['clip']
    offset = int(r['offset'])
    if i not in spans[c]:
        with wave.open(str(Path(sys.argv[1])/'S07'/(i+'.wav'))) as f:
            spans[c][i] = (offset,offset+f.getnframes())
    marks[c].append((offset+int(r['local']),meta[i]['label'],freq[r['window']]))
grid = {(r['component'],int(r['second'])):r for r in read(here/'id-namefour-seconds.csv')}
for c,pool in marks.items():
    spans_c = sorted(spans[c].values())
    start,reach = spans_c[0]
    for a,b in spans_c:
        assert a<=reach
        reach = max(b,reach)
    n = (reach-start)//44100
    pool.sort()
    for s in range(n):
        r = grid.pop((c,s))
        names = set()
        counts = Counter()
        for j,(t,label,rep) in enumerate(pool):
            if (t-start)//44100!=s:
                continue
            names.add(label)
            if rep==1 and (not j or t-pool[j-1][0]>441) and (j+1==len(pool) or pool[j+1][0]-t>441):
                counts[label]+=1
        feasible = len(names)==2 and len(counts)==2 and min(counts.values())>=2
        past = feasible and all(first[name]<r['day'] for name in names)
        assert [int(r[k]) for k in ('slots','eligible','past','ready')]==[n,feasible,past,past and n>=4]
assert not grid
print('Verified all cells and past support')
