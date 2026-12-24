"""Audit opportunity for fixed-grid, two-name mixed seconds before peak search."""
from collections import Counter, defaultdict
from pathlib import Path
from hashlib import sha256
import csv
import sys
import wave
import numpy as np

here = Path(__file__).parent
fs = 44100


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-namefour-{key}.csv').open('w',newline='') as f:
        w = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def audit(root,table):
    meta = {int(r['clip']):r for r in read(here/'id-pooledlag-features.csv',
        '3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')}
    refs = read(table,'5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
    freq = Counter(r['window'] for r in refs)
    affected = {int(r['clip']) for r in refs if freq[r['window']]>1}
    audio = {}
    digest = sha256()
    for i in range(1,363):
        path = root/'S07'/f'{i}.wav'
        digest.update(sha256(path.read_bytes()).digest())
        if i in meta:
            with wave.open(str(path)) as f:
                assert (f.getframerate(),f.getsampwidth(),f.getnchannels())==(fs,2,1)
                audio[i] = np.frombuffer(f.readframes(f.getnframes()),'<i2')
    if digest.hexdigest()!='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3':
        raise ValueError('S07 release mismatch')
    shifts = {}
    groups = defaultdict(list)
    unique = {}
    for r in refs:
        i,w,a,offset = int(r['clip']),r['window'],int(r['local']),int(r['offset'])
        assert shifts.setdefault(i,offset)==offset
        cut = audio[i][a-88:a+353]
        assert len(cut)==441 and max(cut)>min(cut)
        assert unique.setdefault(cut.tobytes(),w)==w
        groups[int(r['component'])].append((a+offset,i,w))
    assert len(unique)==len(freq)==1256 and len(groups)==173 and len(shifts)==len(meta)==231
    components,seconds = [],[]
    for c,marks in sorted(groups.items()):
        crops = {i for t,i,w in marks}
        dates = {meta[i]['day'] for i in crops}
        assert len(dates)==1
        day = dates.pop()
        start = min(shifts[i] for i in crops)
        stop = max(shifts[i]+len(audio[i]) for i in crops)
        x = np.zeros(stop-start,dtype='<i2')
        seen = np.zeros(len(x),bool)
        for i in crops:
            a = shifts[i]-start
            sl = slice(a,a+len(audio[i]))
            assert np.array_equal(x[sl][seen[sl]],audio[i][seen[sl]])
            x[sl] = audio[i]
            seen[sl] = True
        full = [s for s in range(len(x)//fs) if seen[s*fs:(s+1)*fs].all()]
        components.append(dict(component=c,day=day,clips=len(crops),origin=start,span=len(x),
                               gaps=sum(~seen),tail=len(x)%fs,seconds=len(full),anchors=len(marks)))
        prior = {r['label'] for r in meta.values() if r['day']<day}
        clean_prior = {r['label'] for i,r in meta.items() if r['day']<day and i not in affected}
        for s in full:
            pool = [(t,meta[i]['label'],w) for t,i,w in marks if (t-start)//fs==s]
            names = sorted({n for t,n,w in pool})
            original = Counter(n for t,n,w in pool)
            distinct = Counter(n for t,n,w in pool if freq[w]==1)
            clean = Counter(n for t,n,w in pool if freq[w]==1 and
                            sum(abs(t-u)<=441 for u,_,_ in marks)==1)
            def qualifies(counts):
                return int(len(names)==2 and all(counts[n]>=2 for n in names))
            seconds.append(dict(component=c,day=day,second=s,slots=len(full),names=' '.join(names),
                                marks=len(pool),distinct=sum(distinct.values()),isolated=sum(clean.values()),
                                counts=' '.join(str(clean[n]) for n in names),two=int(len(names)==2),
                                raw=qualifies(original),unique=qualifies(distinct),eligible=qualifies(clean),
                                past=int(qualifies(clean) and set(names)<=prior),
                                clean_past=int(qualifies(clean) and set(names)<=clean_prior),
                                quota=int(qualifies(clean) and len(full)>=4),
                                ready=int(qualifies(clean) and set(names)<=prior and len(full)>=4)))
    return components,seconds


if __name__=='__main__':
    components,seconds = audit(*map(Path,sys.argv[1:]))
    write('components',components)
    write('seconds',seconds)
    print('full-second quotas',sorted(Counter(r['seconds'] for r in components).items()))
    print('gaps, partial tails, full seconds',sum(r['gaps'] for r in components),
          sum(r['tail']!=0 for r in components),len(seconds))
    fields = ['marks','distinct','isolated','two','raw','unique','eligible','past','clean_past','quota','ready']
    print('group seconds eligible_components',*fields)
    for key in ['all']+sorted({r['day'] for r in components})+sorted({r['names'] for r in seconds if r['two']}):
        sub = [r for r in seconds if key in ['all',r['day'],r['names']]]
        print(key.replace(' ','/'),len(sub),len({r['component'] for r in sub if r['eligible']}),
              *(sum(r[f] for r in sub) for f in fields))
