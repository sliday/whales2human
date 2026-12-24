"""Check strict links using only crops available by query end and direct byte comparisons."""
import csv
import wave
from pathlib import Path
import sys
from statistics import mean

here = Path(__file__).parent
with (here/'id-sequence.csv').open() as f:
    rows = [r for r in csv.DictReader(f) if r['date']!='2005-01-23' and r['channel']!='2']
keys = ['5560','5561','5703','5727']
counts = []
for ids in [range(1,363),range(777,817)]:
    audio = {}
    for i in ids:
        with wave.open(str(Path(sys.argv[1])/'S07'/f'{i}.wav')) as w:
            fs = w.getframerate()
            width = w.getsampwidth()*w.getnchannels()
            audio[i] = w.readframes(w.getnframes())
    graph = {i:[] for i in ids}
    for i,x in audio.items():
        for j,y in audio.items():
            if i==j:
                continue
            prefix = y[:width*round(.05*fs)]
            n = x.find(prefix)
            while n>=0:
                m = min(len(x)-n,len(y))
                if n%width==0 and x[n:n+m]==y[:m]:
                    graph[i].append((j,n))
                    graph[j].append((i,-n))
                n = x.find(prefix,n+1)
    target = {int(r['clip']):r for r in rows if int(r['clip']) in ids}
    for i,q in target.items():
        offsets = {i:0}
        queue = [i]
        while queue:
            a = queue.pop()
            for b,d in graph[a]:
                t = offsets[a]+d
                if t+len(audio[b])>len(audio[i]):
                    continue
                if b not in offsets:
                    offsets[b]=t
                    queue.append(b)
                assert offsets[b]==t
        prev = sorted((t,j) for j,t in offsets.items() if j in target and t<0
                      and t+len(audio[j])<width*fs)
        if not prev or len(prev)>1 and prev[-2][0]==prev[-1][0]:
            continue
        j = prev[-1][1]
        r = target[j]
        print(j,i,r['label'],q['label'])
        if q['label'] in keys:
            def correct(group):
                costs = [mean(float(z[k]) for z in group) for k in keys]
                return costs.count(min(costs))==1 and keys[costs.index(min(costs))]==q['label']
            counts.append((correct([q]),correct([q,r])))
print('known single pooled',len(counts),*map(sum,zip(*counts)))
