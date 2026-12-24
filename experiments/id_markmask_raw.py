"""Enumerate all needed feature vectors without labels in the mask."""
from collections import defaultdict
import csv
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import sys

import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from id_joint import recordings

anchors = Path(sys.argv[2])/'id-sharedmarks-anchors.csv'
assert sha256(anchors.read_bytes()).hexdigest()=='5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69'
audio = recordings(Path(sys.argv[1]))
with (here/'id-pooledlag-features.csv').open() as f:
    rows = {int(r['clip']):r for r in csv.DictReader(f)}
windows = defaultdict(list)
seen = defaultdict(set)
with anchors.open() as f:
    for r in csv.DictReader(f):
        i,k = int(r['clip']),int(r['local'])
        x = audio[i][k-88:k+353]
        assert len(x)==441 and int(r['mark'])==len(windows[i])+1
        key = rows[i]['day'],x.astype('<i2').tobytes()
        windows[i].append((key,x))
        if np.ptp(x):
            seen[key].add(i)
assert set(rows)==set(windows)
# Independent day-only grouping never consults any label or later-day window.
for date in sorted({r['day'] for r in rows.values()}):
    day_ids = [i for i in windows if rows[i]['day']==date]
    local = defaultdict(set)
    for i in day_ids:
        for _,x in windows[i]:
            if np.ptp(x):
                local[x.astype('<i2').tobytes()].add(i)
    for i in day_ids:
        for key,x in windows[i]:
            assert seen[key]==local[x.astype('<i2').tobytes()]
lags = np.arange(89,221)
starts = np.flatnonzero(np.diff(lags*10000//44100,prepend=-1))


def curve(x):
    v = x-x.mean()
    c = np.correlate(v,v,'full')[440:]
    return abs(c[lags])/c[0] if c[0] else np.zeros(len(lags))


def features(curves,drop):
    keep = [x for j,x in enumerate(curves,1) if j not in drop]
    assert keep
    a = np.mean(keep,axis=0)
    return np.r_[np.maximum.reduceat(a,starts),lags[a.argmax()]]


keys = [f'x{i}' for i in range(9,40)]
with (here/'id-markmask-features.csv').open('w') as f:
    out = csv.writer(f,lineterminator='\n')
    out.writerow(['clip','total','kind','drop',*keys])
    for i,parts in sorted(windows.items()):
        curves = [curve(x) for key,x in parts]
        np.testing.assert_allclose(features(curves,()),[float(rows[i][k]) for k in keys],
                                   atol=1e-12,rtol=0)
        shared = [j for j,(key,x) in enumerate(parts,1) if len(seen[key])>1]
        if not shared:
            continue
        singles = [j for j in range(1,len(parts)+1) if j not in shared]
        for drop in [tuple(shared),*combinations(singles,len(shared))]:
            kind = 'shared' if list(drop)==shared else 'other'
            out.writerow([i,len(parts),kind,'+'.join(map(str,drop)),*features(curves,drop)])
