"""Measure native WAV margins and count legal within-pair offset allocations."""
from collections import Counter,defaultdict
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from statistics import median
import csv
import sys
import wave

here = Path(__file__).parent
root,anchor,folder,prior = map(Path,sys.argv[1:])


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-cropaudit-{key}.csv').open('w') as f:
        w = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def allocations(offsets,allowed):
    vals = sorted(set(offsets))
    counts = tuple(offsets.count(v) for v in vals)

    @lru_cache(None)
    def visit(i,left):
        if i==len(offsets):
            return 1,0,1
        total,movable,deranged = 0,0,0
        for j,x in enumerate(vals):
            if not left[j] or x not in allowed[i]:
                continue
            remaining = list(left)
            remaining[j] -= 1
            n,mask,d = visit(i+1,tuple(remaining))
            if n:
                total += n
                movable |= mask
                if x!=offsets[i]:
                    movable |= 1<<i
                    deranged += d
        return total,movable,deranged
    return visit(0,counts)


meta = {r['clip']:r for r in read(here/'id-pooledlag-features.csv',
        '3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')}
anchors = read(anchor,'5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
peaks = {r['component']:r for r in read(folder/'id-nameoverlap-peaks.csv',
         '479b80fc8bba3e6f75ccd25ecaa9e967e491e21bcd3c2a7fb234cd68dd182afa')}
support = read(prior/'id-nameclock-support.csv','c161d42286ebf483df3980ae95e0a802de50a0ff41a09a17994163bf9a21f1d2')
freq = Counter(r['window'] for r in anchors)
raw = defaultdict(list)
by_clip = defaultdict(list)
for r in anchors:
    raw[r['component']].append((int(r['local'])+int(r['offset']),r['clip'],r['window']))
    by_clip[r['clip']].append(r)
assert set(meta)==set(by_clip)
digest = sha256()
clips = {}
for k in range(1,363):
    i = str(k)
    path = root/'S07'/f'{i}.wav'
    digest.update(sha256(path.read_bytes()).digest())
    if i not in meta:
        continue
    with wave.open(str(path)) as wav:
        assert wav.getframerate()==44100 and wav.getnchannels()==1
        length = wav.getnframes()
    records = by_clip[i]
    c, = {r['component'] for r in records}
    shift, = {int(r['offset']) for r in records}
    local = [int(r['local']) for r in records]
    clips[i] = dict(clip=i,component=c,day=meta[i]['day'],label=meta[i]['label'],
                    length=length,before=min(local),after=length-1-max(local),first=shift+min(local))
if digest.hexdigest()!='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3':
    raise ValueError('S07 release mismatch')
write('clips',list(clips.values()))


def margins():
    for view in ('all','clean','matched'):
        keys = {r['component'] for r in support if r['view']==view}
        for field in ('before','after'):
            xs = [r[field] for r in clips.values() if view=='all' or r['component'] in keys]
            yield dict(view=view,field=field,n=len(xs),lo=min(xs),median=median(xs),hi=max(xs),
                       close=sum(abs(x-22050)<=441 for x in xs))


def feasible(r):
    c = r['component']
    marks = raw[c]
    a,b = sorted({i for _,i,_ in marks},key=lambda i:int(clips[i]['label']))
    diff = clips[b]['first']-clips[a]['first']
    positions = [int(peaks[c]['origin'])+int(p) for p in peaks[c]['picks'].split()]
    offsets = []
    for i in [a,b]:
        clean = [t for t,j,w in marks if j==i and freq[w]==1 and sum(abs(t-u)<=441 for u,_,_ in marks)==1]
        times = clean if r['view']=='clean' else [p for p in positions if any(abs(p-t)<=88 for t in clean)]
        assert len(times)>=2
        offsets.append([t-clips[i]['first'] for t in times])
    def test(delay):
        left = [-clips[a]['before'],delay-clips[b]['before']]
        right = [left[0]+clips[a]['length'],left[1]+clips[b]['length']]
        overlap = min(right)-max(left)
        if delay==diff:
            assert max(right)-min(left)==int(peaks[c]['samples'])
        x,y = offsets[0],[t+delay for t in offsets[1]]
        valid = all(lo<=min(z)<=max(z)<hi for lo,hi,z in zip(left,right,[x,y]))
        ordered = sorted(x+y)
        return overlap>=2205 and valid and min(j-i for i,j in zip(ordered,ordered[1:]))>441
    return diff,test


groups = defaultdict(list)
for r in support:
    if r['view'] in ('clean','matched'):
        groups[r['view'],r['day'],r['names']].append(r)
blocks = []
for (view,day,names),cases in sorted(groups.items()):
    offsets,tests = zip(*map(feasible,cases))
    legal = [{d for d in offsets if test(d)} for test in tests]
    assert all(v in choices for v,choices in zip(offsets,legal))
    n,mask,d = allocations(offsets,legal)
    blocks.append(dict(view=view,day=day,names=names,n=len(cases),components=' '.join(r['component'] for r in cases),
                       offsets=' '.join(map(str,offsets)),distinct=len(set(offsets)),legal=sum(map(len,legal)),
                       permutations=n,derangements=d,movable=mask.bit_count(),
                       can_move=' '.join(r['component'] for i,r in enumerate(cases) if mask&(1<<i))))
write('margins',list(margins()))
write('blocks',blocks)
