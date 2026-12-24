"""Audit 441-sample cuts at all offsets without evaluating any model."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from id_joint import recordings
root = Path(sys.argv[1])
offsets = (0,-22,22,-44,44)


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


anchors = read(root/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
reference = read(root/'id-sharedmarks-decisions.csv','bfe28976c6532cd7b412650075b4bafe6e3ad0a9faf0a849a6e4d01624e99283')
trials = [r for r in reference if '+' not in r['omit']]
audio = recordings(root)
marks = defaultdict(list)
clock = defaultdict(list)
fingerprints = defaultdict(set)
for j,r in enumerate(anchors):
    i,k = int(r['clip']),int(r['local'])
    marks[i].append(k)
    clock[r['component']].append((i,k+int(r['offset'])))
    for delta in offsets:
        v = audio[i][k-88+delta:k+353+delta]
        assert len(v)==441 and np.ptp(v)>0
        fingerprints[sha256(v).digest()].add(i)
ambiguous = {i for group in fingerprints.values() if len(group)>1 for i in group}
for group in clock.values():
    for i,t in group:
        if any(i!=j and abs(t-u)<441+88 for j,u in group):
            ambiguous.add(i)


if __name__=='__main__':
    print(len(marks),'clips',len(anchors),'anchors',len(anchors)*len(offsets),'complete variable cuts')
    print(len(ambiguous),'flagged clips')
    for day in ['all']+sorted(set(r['date'] for r in trials)):
        part = [r for r in trials if day in ('all',r['date'])]
        clean = [r for r in part if int(r['clip']) not in ambiguous]
        print(day,*(v for p in (part,clean) for v in
                    (len(set(r['clip'] for r in p)),sum(r['missing']=='1' for r in p),sum(r['missing']=='0' for r in p))))
