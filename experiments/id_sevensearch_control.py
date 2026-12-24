"""Trace missed anchors and apply the single prespecified 50 ms diagnostic."""
from collections import Counter, defaultdict
from pathlib import Path
import runpy
import sys

import numpy as np


here = Path(__file__).resolve().parent
main = runpy.run_path(str(here/'id_sevensearch.py'))
read = main['base']['read']
rows = read(main['upstream']/'id-riskmono-support.csv',main['pins']['id-riskmono-support.csv'])
ref = {r['component']:r for r in rows}
crops = defaultdict(dict)
for a in read(Path(sys.argv[3]),'5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69'):
    crops[a['component']][int(a['clip'])] = int(a['offset'])
loss = Counter()
pairs = []
incompatible = 0
for r in main['collect']():
    t = np.fromstring(r['reference'],sep=' ',dtype=int)
    incompatible += int(min(np.diff(t))<=2205)
    p = np.fromstring(r['picked'],sep=' ',dtype=int)
    linked = (abs(p[:,None]-t)<=88).any(0)
    lo = r['first']-882
    audio = main['pcm'](crops[r['component']],lo,r['last']+882)
    maxima = main['candidates'](audio)+lo
    position = {v:i for i,v in enumerate(maxima)}
    for missed in t[~linked]:
        pool = maxima[abs(maxima-missed)<=88]
        if not len(pool):
            loss['none'] += 1
        else:
            before = [q for q in p if position[q]<position[pool[0]]]
            if len(before)==7:
                loss['budget'] += 1
            else:
                assert any(abs(q-pool[0])<=441 for q in before)
                loss['suppressed'] += 1
    if r['rows']==2:
        labels = np.fromstring(ref[r['component']]['clips'],sep=' ',dtype=int)
        cuts = audio[(t-lo)[:,None]+np.arange(-88,353)].astype(float)
        rms = np.sqrt(((cuts-cuts.mean(1,keepdims=True))**2).mean(1))
        low,high = sorted((np.median(rms[labels==k]),linked[labels==k].mean()) for k in set(labels))
        assert low[0]<high[0]
        pairs.append((r['day'],low[1],high[1]))
print('lost',dict(loss))
print('two-row subset, count, mean quieter louder recovery, quiet wins ties loud wins')


def summary(label,rows):
    q,l = np.array([r[1:] for r in rows]).T
    print(label,len(rows),round(q.mean(),5),round(l.mean(),5),sum(q>l),sum(q==l),sum(q<l))


summary('all',pairs)
for d in sorted({p[0] for p in pairs}):
    summary('only'+d,[p for p in pairs if p[0]==d])
    summary('omit'+d,[p for p in pairs if p[0]!=d])
data = list(main['collect'](2205))
print('reference spacing <=50ms',incompatible,'returned fewer than seven',
      sum(len(r['picked'].split())<7 for r in data))
main['report'](data,'long')
main['report']([r for r in data if r['rows']==2],'long double')
