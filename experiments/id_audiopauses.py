"""Audit stereo crop overlap and cluster frozen channel-change indicators."""
from collections import defaultdict
import csv
from decimal import Decimal as D
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import mean
import sys
import wave

here = Path(__file__).resolve().parent
root, channel = map(Path,sys.argv[1:])
hz = 120000


def read(path, digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-audiopauses-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


manifest = dict(reversed(s.split()) for s in (here/'stereo-caller-label.sha256').read_text().splitlines())
src = read(root/'S19A/retagged.csv',manifest['S19A/dswp-2014-2016-retagged-maor-2025.csv'])[:218]
rec = list(dict.fromkeys(r['REC'] for r in src))
idx = sorted(range(218),key=lambda j:(rec.index(src[j]['REC']),int(src[j]['Whale']),j))
mapping = dict(zip([i for i in range(1204,1423) if i!=1390],idx,strict=True))
dc = read(root/'S01/DominicaCodas.csv','53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45')
links = {int(r['clip']):dc[int(r['line'])-2] for r in read(here/'s07-join-audit/clip-rows.csv',
         '32e6191d3bbe28b43680dcec09abe1e69843de86059a2cb1be63a83ea081ba55')}
centers = {int(r['clip']):list(map(int,r['positions'].split())) for r in read(
    channel/'id-audiochannel-inventory.csv','f6db221f3b334321a44255f4ce21cddf93c45e72bc9466733e59657ed2f91e69')
    if r['reason']=='used' and r['day']=='2015-03-02'}
assert len(centers)==172
pcm, start, end, marks = {},{},{},{}
for i,j in mapping.items():
    r = src[j]
    assert r['Tag']=='sw061b'
    start[i] = D(r['TsTo'])
    end[i] = start[i]+D(r['Duration'])
    path = root/f'S07/{i}.wav'
    assert sha256(path.read_bytes()).hexdigest()==manifest[f'S07/{i}.wav']
    with wave.open(str(path)) as f:
        assert (f.getframerate(),f.getnchannels())==(hz,2)
        assert abs(f.getnframes()-round(hz*(D(r['Duration'])+1)))<=2
        if i not in centers:
            continue
        assert links[i]['codaNUM2018']==r['codaNUM2018']
        assert f.getsampwidth()==2
        pcm[i] = f.readframes(f.getnframes())
    marks[i] = {60000+round(hz*sum(D(r[f'ICI{k}']) for k in range(1,m+1)))
                for m in range(int(r['nClicks']))}
assert set(pcm)==set(centers)
graph = {key:defaultdict(set) for key in ('feature','crop','possible','episode')}


def join(key,a,b):
    graph[key][a].add(b)
    graph[key][b].add(a)


for a,b in combinations(sorted(mapping,key=start.get),2):
    if start[b]-end[a]<=10:
        join('episode',a,b)
pairs = []
for a,b in combinations(sorted(pcm,key=start.get),2):
    shift = (start[b]-start[a])*hz
    if shift>len(pcm[a])//4+1200:
        continue
    join('possible',a,b)
    matches = []
    for lag in range(round(shift)-600,round(shift)+601):
        x,y = max(lag,0)*4,max(-lag,0)*4
        size = min(len(pcm[a])-x,len(pcm[b])-y)
        if size>=4800 and pcm[a][x:x+128]==pcm[b][y:y+128] and pcm[a][x:x+size]==pcm[b][y:y+size]:
            matches.append((lag,size//4))
    row = dict(a=a,b=b,nominal_frames=shift,matches=len(matches),lag='',frames='',shared_marks='',cuts='')
    if len(matches)==1:
        join('crop',a,b)
        lag,size = matches[0]
        shared = len(marks[a]&{m+lag for m in marks[b]})
        cuts = sum(abs((i-j)*400-lag*147)<441*400 for i in centers[a] for j in centers[b])
        if cuts:
            join('feature',a,b)
        row.update(lag=lag,frames=size,shared_marks=shared,cuts=cuts)
    pairs.append(row)
write('pairs',pairs)
scores = {(int(r['clip']),r['model']):r for r in read(channel/'id-audiochannel-scores.csv',
          '604b944c5b873234f0bbdbd607374da8ffc1f77526ace452c3b4fff7028bda3c') if r['day']=='2015-03-02'}
assert len(scores)==344
summary,groups,members = [],[],[]
for key,adj in graph.items():
    seen = set()
    parts = []
    for i in sorted(centers):
        if i in seen:
            continue
        reached,todo = {i},[i]
        while todo:
            u = todo.pop()
            todo.extend(adj[u]-reached)
            reached.update(adj[u])
        seen.update(reached)
        part = sorted(reached&centers.keys())
        parts.append(part)
        for c in part:
            members.append(dict(mode=key,group=i,clip=c,s19a_line=mapping[c]+2,
                                size=len(part),unscored=len(reached)-len(part)))
    assert sum(map(len,parts))==172
    for model in ('full','profile'):
        for metric in ('winner','order','gate'):
            def change(c):
                r = scores[c,model]
                return int(r['a_'+metric]!=r['b_'+metric])
            counts = [sum(map(change,p)) for p in parts]
            rates = [n/len(p) for p,n in zip(parts,counts)]
            omitted = []
            for p,n,v in zip(parts,counts,rates):
                other = (sum(rates)-v)/(len(parts)-1) if len(parts)>1 else ''
                omitted.append(other)
                groups.append(dict(mode=key,model=model,metric=metric,group=p[0],size=len(p),
                                   changes=n,rate=v,without=other))
            summary.append(dict(mode=key,model=model,metric=metric,groups=len(parts),
                                largest=max(map(len,parts)),singleton=sum(len(p)==1 for p in parts),
                                changes=sum(counts),changed_groups=sum(n>0 for n in counts),
                                clip_rate=sum(counts)/172,group_rate=mean(rates),
                                low=min(omitted),high=max(omitted)))
write('members',members)
write('groups',groups)
write('summary',summary)
