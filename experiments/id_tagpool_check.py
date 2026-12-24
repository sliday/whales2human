"""Reallocate by repeated best available rank and verify scalar assignments."""
import csv
from collections import defaultdict, Counter
from pathlib import Path
import sys


def read(path):
    with open(path) as f:
        return list(csv.DictReader(f))


tag = {(r['channel'],int(r['second'])):r for r in read(sys.argv[1])}
roles = {int(r['second']):list(map(int,r['roles'].split())) for r in read(sys.argv[2])}
groups = defaultdict(dict)
for r in read(Path(__file__).with_name('id-tagpool-decisions.csv')):
    groups[r['channel'],r['omit'],r['method']][int(r['second'])] = r
for (c,o,m),group in groups.items():
    seconds = sorted(s for (ch,s),r in tag.items() if ch==c and r['cluster']!=o)
    assert seconds==sorted(group)
    heights = {s:list(map(float,tag[c,s]['heights'].split())) for s in seconds}
    start = {s:int(tag[c,s]['gap']) for s in seconds}
    end = start.copy()
    for s in seconds:
        if m=='uniform':
            chosen = s
        else:
            def value(j):
                h = heights[j]
                return h[end[j]]/(h[start[j]-1] if m=='relative' else 1)
            chosen = max((j for j in seconds if end[j]<13),key=value)
        end[chosen]+=1
    clips = Counter()
    for s,r in group.items():
        assert int(r['slots'])==end[s]-start[s]
        targets = list(map(int,tag[c,s]['targets'].split()))
        hits = Counter()
        for i,p in enumerate(map(int,tag[c,s]['picks'].split())):
            if i>=end[s]:
                break
            distances = [abs(p-t) for t in targets]
            best = min(distances)
            if best<=240:
                for j,d in enumerate(distances):
                    if d==best:
                        hits[roles.get(s,[-1]*len(targets))[j]]+=1/distances.count(best)
            if i==start[s]-1:
                base = hits.copy()
        gain = hits-base
        assert sum(gain.values())==float(r['added'])
        assert gain[0]==float(r['gain0']) and gain[1]==float(r['gain1'])
        assert int(r['joint'])==int(min(hits[0],hits[1])>=2)
        clips[r['clip']]+=gain[0]
    if o=='none':
        print(c,m,'top clips by added Focal 0 matches',clips.most_common(3))
print(len(groups),'reallocations checked')
