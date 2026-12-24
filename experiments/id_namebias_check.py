"""Independent scalar RMS arithmetic, exact distance ties and swap enumeration."""
import csv
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import product
from math import sqrt,isclose
from pathlib import Path
from statistics import median
import sys
import wave
import struct

here = Path(__file__).parent
root,ap,qp = map(Path,sys.argv[1:])


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


anchors = read(ap)
freq = Counter(a['window'] for a in anchors)
levels = defaultdict(dict)
blocks = {}
queries = read(qp)
rows = read(here/'id-namebias-decisions.csv')
clips = {r['clip']:r for r in read(here/'id-pooledlag-features.csv')}
for r in anchors:
    i,a = r['clip'],int(r['local'])
    with wave.open(str(root/'S07'/(i+'.wav'))) as f:
        f.setpos(a-88)
        cut = struct.unpack('<441h',f.readframes(441))
    levels[i][a] = sqrt(441*sum(x*x for x in cut)-sum(cut)**2)/441/32768
    blocks[i] = r['component']
skip = {r['clip'] for r in anchors if freq[r['window']]>1}
for r,q in zip(rows,queries,strict=True):
    for j in ('0','1'):
        level = median(levels[q['clip'+j]][int(a)] for a in q['anchors'+j].split())
        past = defaultdict(list)
        for i,v in clips.items():
            if i not in skip and v['day']<q['day'] and v['label']==clips[q['clip'+j]]['label']:
                past[blocks[i]].append(median(levels[i].values()))
        gallery = median(map(median,past.values()))
        assert isclose(level,float(r['query_rms'+j]),rel_tol=1e-12)
        assert isclose(gallery,float(r['prior_rms'+j]),rel_tol=1e-12)
    x,y,a,b = (Decimal(r[k]) for k in ('query_rms0','query_rms1','prior_rms0','prior_rms1'))
    change = abs(x-b)+abs(y-a)-abs(x-a)-abs(y-b)
    assert float(r['rms'])==(.5 if not change else int(change>0))
    assert float(r['higher'])==int((x>y)==(a>b))
    assert float(r['higher'])==float(r['fixed'])

# Factor the enumeration by pair. Each component has a single label pair.
assert len({r['component'] for r in rows})==len({(r['component'],r['names']) for r in rows})
options = []
for pair in sorted({r['names'] for r in rows}):
    sub = [r for r in rows if r['names']==pair]
    ids = sorted({r['component'] for r in sub})
    feasible = []
    for bits in product([0,1],repeat=len(ids)):
        subset = [r for r in sub if bits[ids.index(r['component'])]]
        if all(sum(1 if r[k]==pair.split()[0] else -1 for r in subset)==0 for k in ['first','louder']):
            feasible.append(bits)
    support = sum(len(set(b))>1 for b in zip(*feasible))
    print(pair,'components',len(ids),'mobile',support,'patterns',len(feasible))
    options.append([sum(float(r['lag'])==1 and bits[ids.index(r['component'])] for r in sub)
                    for bits in feasible])
dist = Counter(map(sum,product(*options)))
print('admissible',sum(dist.values()),'no loss',dist[0])
assert sum(dist.values())==625 and dist[0]==4
