"""Cross-check exact frozen peaks and reference orientation by direct correlations."""
from collections import defaultdict
from pathlib import Path
import csv
import sys
import numpy as np
import wave

here = Path(__file__).parent
root,anchors,queries,peaks = map(Path,sys.argv[1:])


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def get(path):
    return {(r['component'],r['second']):r for r in read(path)}


def estimate(i,centers):
    with wave.open(str(root/'S07'/f'{i}.wav')) as wav:
        x = np.frombuffer(wav.readframes(wav.getnframes()),'<i2')
    curves = []
    for t in centers:
        y = x[t-88:t+353].astype(float)
        y -= y.mean()
        ac = np.correlate(y,y,'full')[440:]
        curves.append(abs(ac[89:221])/ac[0])
    return int(np.argmax(curves[0]+curves[1]))+89


q,grid = get(queries),get(peaks)
offset = {(r['component'],r['clip']):int(r['offset']) for r in read(anchors)}
for key,r in get(here/'id-namechain-decisions.csv').items():
    cell = grid[key]
    base = int(cell['origin'])+int(key[1])*44100
    found = 0
    values = []
    for g in '01':
        i = q[key]['clip'+g]
        positions = [base+int(p)-offset[key[0],i] for p in cell['picks'].split()]
        centers = [p for p in positions if any(abs(p-int(a))<=88 for a in q[key]['anchors'+g].split())]
        found += len(centers)
        if int(r['complete']):
            assert len(centers)==2
            values.append(estimate(i,centers))
            assert values[-1]==int(r['moved'+g])
    assert found==int(r['recovered'])
    if len(values)==2:
        a,b = values
        u,v = (float(q[key]['median'+g]) for g in '01')
        delta = abs(a-v)+abs(b-u)-abs(a-u)-abs(b-v)
        assert .5+.5*np.sign(delta)==float(r['moved'])
print('Verified frozen anchor survival and all complete shifted lag decisions')
