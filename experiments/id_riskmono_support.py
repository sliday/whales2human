"""Audit support for seven isolated marks per S07 mono PCM component."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import sys
import wave

import numpy as np

here = Path(__file__).resolve().parent


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open() as f:
        return list(csv.DictReader(f))


def samples(i):
    with wave.open(str(Path(sys.argv[1])/'S07'/f'{i}.wav')) as f:
        assert (f.getframerate(),f.getsampwidth(),f.getnchannels())==(44100,2,1)
        return np.frombuffer(f.readframes(f.getnframes()),dtype='<i2')


def support():
    meta = {int(r['clip']):r for r in read(here/'id-pooledlag-features.csv',
            '3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')}
    anchors = read(Path(sys.argv[2]),'5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
    components = defaultdict(list)
    shift = {}
    observed = {}
    for r in anchors:
        clip = int(r['clip'])
        shift[clip] = int(r['offset'])
        components[int(r['component'])].append((shift[clip]+int(r['local']),clip,int(r['window'])))
    freq = Counter(w for marks in components.values() for _,_,w in marks)
    records = []
    possible = Counter()
    losses = Counter()
    for comp,marks in sorted(components.items()):
        crops = {clip:samples(clip) for _,clip,_ in marks}
        dates = {meta[i]['day'] for i in crops}
        assert len(dates)==1
        for t,i,w in marks:
            a = t-shift[i]
            cut = crops[i][a-88:a+353]
            assert len(cut)==441 and np.ptp(cut.astype(float))>0
            key = sha256(cut).digest()
            assert observed.setdefault(key,w)==w
        sorted_marks = sorted(marks)
        clean = [(t,i) for t,i,w in sorted_marks if freq[w]==1 and
                 all(abs(t-u)>441 for u,_,v in marks if w!=v)]
        if len(clean)<7:
            losses['fewer than seven isolated'] += 1
            continue
        options = []
        for j in range(len(clean)-6):
            seven = clean[j:j+7]
            if seven[-1][0]-seven[0][0]>88200:
                continue
            lo,hi = seven[0][0]-1411,seven[-1][0]+353
            x = np.zeros(hi-lo,dtype=np.int16)
            seen = np.zeros(hi-lo,dtype=bool)
            common = []
            for i,pcm in crops.items():
                a,b = max(lo,shift[i]),min(hi,shift[i]+len(pcm))
                if b<=a:
                    continue
                sl = slice(a-lo,b-lo)
                view = pcm[a-shift[i]:b-shift[i]]
                assert np.all(x[sl][seen[sl]]==view[seen[sl]])
                x[sl] = view
                seen[sl] = True
                if a==lo and b==hi:
                    common.append(i)
            if not seen.all():
                continue
            ids = [i for _,i in seven]
            names = [meta[i]['label'] for i in ids]
            idx = np.array([t-lo for t,_ in seven])[:,None]+np.arange(-88,353)
            options.append(dict(component=comp,day=next(iter(dates)),rows=len(set(ids)),
                                names=len(set(names)),common=int(bool(common)),
                                clipped=int(abs(x[idx].astype(float)).max()>=.999*32768),
                                clips=' '.join(map(str,ids)),times=' '.join(str(t) for t,_ in seven)))
        if not options:
            losses['no two-second span or coverage'] += 1
            continue
        possible.update({(r['rows'],r['names']) for r in options})
        records.append(options[0])
    assert len(observed)==len(freq)==1256
    print('components',len(components),'anchors',len(anchors),'unique audio cuts',len(observed))
    print('losses',dict(losses),'timing',len(records),'clipped',sum(r['clipped'] for r in records))
    print('upper counts including all starts per component',sorted(possible.items()))
    kept = [r for r in records if not r['clipped']]
    for group in ['all','common']+sorted({r['day'] for r in kept}):
        rows = [r for r in kept if group=='all' or (group=='common' and r['common']) or r['day']==group]
        print(group,len(rows),'(rows,names): count',sorted(Counter((r['rows'],r['names']) for r in rows).items()))
    return records


if __name__=='__main__':
    data = support()
    with (here/'id-riskmono-support.csv').open('w') as f:
        out = csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(data)
