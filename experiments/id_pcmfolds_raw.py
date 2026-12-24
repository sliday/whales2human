"""List exact 1102-sample links among the #1754 clips."""
from collections import defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here/'s07-join-audit'))
from common import read_pcm

files = {i:Path(sys.argv[1])/'S07'/f'{i}.wav' for i in range(1,363)}
digest = sha256(b''.join(sha256(p.read_bytes()).digest() for p in files.values()))
assert digest.hexdigest()=='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3'
with (here/'id-pooledlag-features.csv').open() as f:
    ids = [int(r['clip']) for r in csv.DictReader(f)]

audio = {i:read_pcm(str(files[i]))[0][:,0].astype(np.int64) for i in ids}
w = 1102
blocks = defaultdict(list)
for i,x in audio.items():
    for k in range(0,len(x)-w+1,w):
        b = x[k:k+w]
        if np.ptp(b):
            blocks[b@b].append((i,k))
keys = np.array(sorted(blocks))
edges = set()
for i,x in audio.items():
    s = np.r_[0,np.cumsum(x*x)]
    e = s[w:]-s[:-w]
    pos = np.searchsorted(keys,e)
    for k in np.flatnonzero(np.r_[keys,-1][pos]==e):
        for j,h in blocks[e[k]]:
            if i!=j and np.array_equal(x[k:k+w],audio[j][h:h+w]):
                edges.add(tuple(sorted((i,j))))
with (here/'id-pcmfolds-edges.csv').open('w') as f:
    out = csv.writer(f,lineterminator='\n')
    out.writerow(['a','b'])
    out.writerows(sorted(edges))
