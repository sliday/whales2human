"""Check the score by sorting, and features by direct dot products."""
from collections import defaultdict
from pathlib import Path
import csv
import sys
import numpy as np
import soundfile as sf

here = Path(__file__).parent
root,ap = map(Path,sys.argv[1:])


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


shifts = defaultdict(dict)
for r in read(ap):
    shifts[r['component']][r['clip']] = int(r['offset'])
tables = {(r['component'],r['second'],r['method']):r for r in read(here/'id-namesupport-decisions.csv')}
for r in read(here/'id-namesupport-support.csv'):
    c,s = r['component'],r['second']
    origin = min(shifts[c].values())
    start = origin+44100*int(s)
    obs = np.full((4,441),np.nan)
    for i,offset in shifts[c].items():
        x = sf.read(root/'S07'/(i+'.wav'))[0]
        for j,p in enumerate(map(int,r['peaks'].split())):
            idx = start+p+np.arange(-88,353)-offset
            valid = (idx>=0)&(idx<len(x))
            obs[j,valid] = x[idx[valid]]
    obs -= obs.mean(axis=1,keepdims=True)
    assert np.isfinite(obs).all()
    lag = [89+np.argmax([abs(x[:-i]@x[i:]) for i in range(89,221)]) for x in obs]
    for name,v in [('lag',np.array(lag)),('log_rms',np.log(np.std(obs,axis=1)))]:
        row = tables.pop((c,s,name))
        np.testing.assert_allclose(v,np.fromstring(row['values'],sep=' '),atol=1e-12,rtol=0)
        order = np.argsort(v)
        a,b,d,e = v[order]
        denom = e-a+d-b
        score = 2*(d-b)/denom if denom else 0
        assert abs(float(row['gain'])-score)<1e-12
        assert int(row['issued'])==(score>=.75)
        if score>=.75:
            group = order[:2] if 0 in order[:2] else order[2:]
            assert int(row['paired_rank'])==1+max(group)
assert not tables
print('Verified all 514 feature sets and partition offers')
