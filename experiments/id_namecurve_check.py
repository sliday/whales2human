"""Verify direct lag products and inverse-count weighted gallery construction."""
from collections import defaultdict, Counter
from pathlib import Path
import csv
import sys
import wave
import numpy as np

here = Path(__file__).parent
root,ap,qp,center = map(Path,sys.argv[1:])


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


meta = {r['clip']:r for r in read(here/'id-pooledlag-features.csv')}
audio = {}
for i in meta:
    with wave.open(str(root/'S07'/(i+'.wav'))) as w:
        audio[i] = np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)


def profile(i,a):
    v = audio[i][a-88:a+353]
    v = v-v.mean()
    return np.array([abs(v[t:]@v[:-t]) for t in range(89,221)])/(v@v)


anchors = read(ap)
freq = Counter(r['window'] for r in anchors)
excluded = {r['clip'] for r in anchors if freq[r['window']]>1}
component = {r['clip']:r['component'] for r in anchors}
examples = defaultdict(list)
for r in anchors:
    i = r['clip']
    if i not in excluded:
        examples[i].append(profile(i,int(r['local'])))
centers = {(r['clip'],r['anchor']):int(r['center']) for r in read(center/'id-namecenter-marks.csv')}
queries = {(r['component'],r['second']):r for r in read(qp)}
rows = read(here/'id-namecurve-decisions.csv')
for r in rows:
    query = queries[r['component'],r['second']]
    qs,gs = [],[]
    for j in ('0','1'):
        i = query['clip'+j]
        locations = query['anchors'+j].split()
        if r['mode']=='refined':
            locations = [centers[i,a] for a in locations]
        qs.append(sum(profile(i,int(a)) for a in locations)/2)
        past = [u for u in examples if meta[u]['day']<r['day'] and meta[u]['label']==meta[i]['label']]
        n = Counter(component[u] for u in past)
        gs.append(sum(v/(len(n)*n[component[u]]*len(examples[u])) for u in past for v in examples[u]))
    for order,key in [(gs,'cost'),(gs[::-1],'swap')]:
        value = sum(np.linalg.norm(x-y)**2/132 for x,y in zip(qs,order))
        assert abs(value-float(r[key]))<1e-14
print('Verified',len(rows),'paired costs')
