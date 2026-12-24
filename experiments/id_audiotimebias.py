"""Audit clock support without reading acoustic prediction columns."""
from collections import defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from statistics import mean
import struct
import sys
import numpy as np
from openpyxl import load_workbook

root = Path(sys.argv[1])
work = Path(__file__).resolve().parent


def checked(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    return path


def read(path,digest):
    with checked(path,digest).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def study(key,name,digest):
    return read((root if key=='pcmshort' else work)/f'id-{key}-{name}.csv',digest)


meta = read(root/'id-audioindependence-components.csv',
            '9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')
dc = dict(enumerate(read(root/'S01/DominicaCodas.csv',
            '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'),2))
marks = defaultdict(list)
for r in read(root/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69'):
    marks[int(r['clip'])].append(int(r['local']))
keep = {int(r['clip']) for r in study('audioscreen','clips','ceda78799c10096e0b46d2cd72505e86df4b8a5ae3fc52bf4485824325e4a427')
        if int(r['keep'])}
trials = [(int(r['query']),int(r['same']),int(r['rival']))
          for r in study('audiolink','triples','0577b6c6125720a7870f119520cc6578798a120e04d190298ebc6c2a0d6008fd')
          if {int(r[k]) for k in ('query','same','rival')}<=keep]
quartets = [(int(r['a']),int(r['b'])) for r in study('audioassignment','quartets',
             '73d1a3b5374f1bcb9c1d6b035a4a573fa6cdc4498fc01f3225c4f9bdda486036')]
assert len(trials)==2656 and len(quartets)==485
day,label,dur = {},{},{}
nums = set()
for r in meta:
    i = int(r['clip'])
    if i in keep:
        s = dc[int(r['line'])]
        day[i],label[i],dur[i] = r['day'],r['label'],Decimal(s['Duration'])
        nums.add(s['codaNUM2018'])
assert len(day)==229 and all(d.startswith('2005') for d in day.values())
w = load_workbook(checked(root/'S24G/gero2016_identity_cues_ici.xlsx',
        '832718e7a5802bfcd050b1146c04efff6baa59dd752018847f8c37b57d6ad6bc'),read_only=True)
print('Headers',tuple(dc[2]),next(w.active.values))
assert all(len(str(r[-1]))<=10 for r in list(w.active.values)[1:])
timed = read(root/'S01/sperm-whale-dialogues.csv','1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2')
tags = read(root/'S19A/dswp-2014-2016-retagged-maor-2025.csv',
            '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
rec = {r['REC'] for r in timed}
print('REC total, unmatched, number overlap',len(rec),len(rec-{r['REC'] for r in tags}),
      len(nums.intersection(r['codaNUM2018'] for r in tags)),sorted({r['Date'][-4:] for r in tags}))

assert {s[:6] for s in rec}<={r['Tag'] for r in tags}
assert not nums.intersection(r['codaNUM2018'] for r in tags)
pcm = {}
digest = sha256()
for i in range(1,363):
    data = (root/f'S07/{i}.wav').read_bytes()
    digest.update(sha256(data).digest())
    assert data[:4]==b'RIFF' and data[8:16]==b'WAVEfmt ' and data[36:40]==b'data'
    assert struct.unpack_from('<IHHIIHH',data,16)==(16,1,1,44100,88200,2,16)
    assert struct.unpack_from('<I',data,40)[0]==len(data)-44
    pcm[i] = np.frombuffer(data,dtype='<i2',offset=44)
assert digest.hexdigest()=='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3'
edges = study('pcmshort','all','c57f4055af1861fb04c3308a0aadb5bbc8d380bf89313ad462a2611cc0575940')
graph = defaultdict(list)
for r in edges:
    a,b,u,v,n = [int(r[k]) for k in ('a','b','start_a','start_b','frames')]
    z = pcm[a][u:u+n]
    assert len(z)==n>=64 and z.min()!=z.max() and np.array_equal(z,pcm[b][v:v+n])
    graph[a].append((b,u-v))
    graph[b].append((a,v-u))
offset = {}
for i in pcm:
    if i in offset:
        continue
    stack = [(i,0)]
    while stack:
        j,t = stack.pop()
        if j in offset:
            assert offset[j]==(i,t)
            continue
        offset[j] = i,t
        stack.extend((k,t+s) for k,s in graph[j])
print('Runs and components',len(edges),len({x for x,t in offset.values()}))


def level(i):
    cuts = [pcm[i][m-88:m+353].astype(float) for m in marks[i]]
    assert all(len(x)==441 for x in cuts)
    return mean(10*np.log10(x.var()) for x in cuts)


def connected(a,b):
    return offset[a][0]==offset[b][0]


sub = defaultdict(lambda:(set(),set()))
for q,a,b in trials:
    left,right = sub[q,label[b]]
    left.add(a)
    right.add(b)
possible = set()
for (q,w),(left,right) in sub.items():
    for a,b in product(left,right):
        lengths = [dur[k] for k in (q,a,b)]
        if connected(a,b) and max(lengths)<=Decimal('1.10')*min(lengths):
            possible.add((q,a,b))
assert all(not connected(a,b) for q,a,b in trials)
levels = {i:level(i) for _,a,b in trials for i in (a,b)}
rows = []
for d in sorted(set(day.values())):
    links = [(a,b) for a,b in combinations(sorted(day),2)
             if day[a]==day[b]==d and label[a]!=label[b] and connected(a,b)]
    for name,pairs in [('triple',[(a,b) for q,a,b in trials]),('quartet',quartets)]:
        group = [tuple(sorted((a,b))) for a,b in pairs if day[a]==d]
        assert all(day[a]==day[b] for a,b in group)
        close = [(a,b) for a,b in group if abs(levels[a]-levels[b])<=3]
        rows.append(dict(day=d,panel=name,trials=len(group),pairs=len(set(group)),
                         close_trials=len(close),close_pairs=len(set(close)),
                         timed_pairs=sum(connected(a,b) for a,b in set(group)),
                         close_timed_pairs=sum(connected(a,b) for a,b in set(close)),
                         connected_cross_label=len(links),
                         alternate_pairs=len({tuple(sorted((a,b))) for q,a,b in possible if day[a]==d}),
                         alternate_triples=sum(day[a]==d for q,a,b in possible)))
with Path(__file__).with_name('id-audiotimebias-support.csv').open('w',newline='') as f:
    writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
