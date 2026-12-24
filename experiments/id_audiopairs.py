"""Cross-channel paired retrieval with same or disjoint click sets."""
from decimal import Decimal
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import mean
import csv
import sys
import wave
import numpy as np
from scipy.signal import resample_poly

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-audiopairs-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


members = read(Path(sys.argv[3]),'e5c1a42662e96ff8bad2c1e6f5718a8db616ec4bab9665c391b0fe4849edb79f')
epi = {int(r['clip']):r['group'] for r in members if r['mode']=='episode'}
crop = {int(r['clip']):r['group'] for r in members if r['mode']=='possible'}
src = read(root/'S19A/retagged.csv','17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
dur = {int(r['clip']):Decimal(src[int(r['s19a_line'])-2]['Duration']) for r in members}
dc = read(root/'S01/DominicaCodas.csv','53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45')
links = {int(r['clip']):dc[int(r['line'])-2] for r in read(here/'s07-join-audit/clip-rows.csv',
         '32e6191d3bbe28b43680dcec09abe1e69843de86059a2cb1be63a83ea081ba55')}
centers = {int(r['clip']):sorted(set(map(int,r['positions'].split()))) for r in read(
    Path(sys.argv[2]),'f6db221f3b334321a44255f4ce21cddf93c45e72bc9466733e59657ed2f91e69')
    if r['reason']=='used' and r['day']=='2015-03-02'}
assert len(centers)==172 and centers.keys()==crop.keys()==epi.keys()
kind = {c:links[c]['CodaType'].strip() for c in centers}
count = {c:int(float(links[c]['nClicks'])) for c in centers}
good = {c for c,t in centers.items() if len(t)>=4 and min(np.diff(t))>=486}
support = []


def ratio(a,b):
    return max(dur[a],dur[b])/min(dur[a],dur[b])


def report(step,pairs):
    ids = {i for p in pairs for i in p}
    support.append(dict(step=step,pairs=len(pairs),clips=len(ids),components=len({crop[i] for i in ids}),
                        episodes=len({epi[i] for i in ids})))


pairs = list(combinations(sorted(centers),2))
for step,test in [
    ('all',lambda a,b:True),
    ('separated',lambda a,b:a in good and b in good),
    ('episode',lambda a,b:epi[a]==epi[b]),
    ('crop',lambda a,b:crop[a]!=crop[b]),
    ('type',lambda a,b:kind[a]==kind[b] and kind[a].lower() not in ('','0','na','unknown')),
    ('count',lambda a,b:count[a]==count[b]),
    ('detected',lambda a,b:len(centers[a])==len(centers[b])),
    ('duration',lambda a,b:ratio(a,b)<=Decimal('1.10'))]:
    pairs = [p for p in pairs if test(*p)]
    report(step,pairs)


def greedy(pool):
    chosen, used = set(),set()
    for a,b in sorted(pool,key=lambda p:(ratio(*p),*p)):
        if not used.intersection((crop[a],crop[b])):
            chosen.add((a,b))
            used.update((crop[a],crop[b]))
    return chosen


named = [p for p in pairs if 'NOISE' not in kind[p[0]].upper()]
pools = dict(all_pairs=pairs,greedy=greedy(pairs),named=named,named_greedy=greedy(named))
for k,v in pools.items():
    report(k,v)
write('support',support)
manifest = dict(reversed(s.split()) for s in (here/'stereo-caller-label.sha256').read_text().splitlines())
lags = np.arange(89,221)
bins = np.flatnonzero(np.diff(lags*10000//44100,prepend=-1))
values = {}
for i in sorted({i for p in pairs for i in p}):
    path = root/f'S07/{i}.wav'
    assert sha256(path.read_bytes()).hexdigest()==manifest[f'S07/{i}.wav']
    with wave.open(str(path)) as f:
        assert (f.getframerate(),f.getsampwidth(),f.getnchannels())==(120000,2,2)
        pcm = np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').reshape(-1,2)
    for ch,x in enumerate(resample_poly(pcm.astype(float),147,400,axis=0).T):
        for part,times in [('all',centers[i]),('odd',centers[i][::2]),('even',centers[i][1::2])]:
            curves,level = [],[]
            for t in times:
                v = x[t-88:t+353]
                assert len(v)==441
                u = v-v.mean()
                ac = np.correlate(u,u,'full')[440:]
                assert ac[0]>0
                curves.append(abs(ac[lags])/ac[0])
                level.append(10*np.log10(ac[0]/441))
            y = np.maximum.reduceat(np.mean(curves,axis=0),bins)
            assert len(y)==30 and np.linalg.norm(y)>0
            values[i,ch,part] = y/np.linalg.norm(y),mean(level)


def compare(x,y,z):
    a,b,c = values[x],values[y],values[z]
    return (a[0]@b[0]-a[0]@c[0], abs(a[1]-c[1])-abs(a[1]-b[1]))


rows,lookup = [],{}
for a,b in pairs:
    row = dict(a=a,b=b,episode=epi[a],kind=kind[a],n=count[a],detected=len(centers[a]),
               ratio=round(float(ratio(a,b)),7),greedy=int((a,b) in pools['greedy']),
               named_greedy=int((a,b) in pools['named_greedy']))
    for mode,parts in [('same',[('all','all')]),('split',[('odd','even'),('even','odd')])]:
        gains = [compare((i,ch,p),(i,1-ch,q),(j,1-ch,q)) for i,j in [(a,b),(b,a)]
                 for ch in [0,1] for p,q in parts]
        for metric,delta in zip(('profile','level'),zip(*gains)):
            row[mode+'_'+metric] = mean(1 if v>0 else 0 if v<0 else .5 for v in delta)
    rows.append(row)
    lookup[a,b] = row
write('pairs',rows)
stats = []
for k,pool in pools.items():
    days = sorted({epi[a] for a,b in pool})
    for cut,d in [('all','')]+[(c,e) for c in ('episode','omit') for e in days]:
        groups = [e for e in days if not d or (e==d)==(cut=='episode')]
        sample = [lookup[p] for p in sorted(pool) if epi[p[0]] in groups]
        r = dict(pool=k,cut=cut,episode=d,groups=len(groups),pairs=len(sample),
                 clips=len({s[c] for s in sample for c in ('a','b')}))
        for mode in ('same','split'):
            for metric in ('profile','level'):
                name = mode+'_'+metric
                r[name] = mean(mean(s[name] for s in sample if s['episode']==e) for e in groups)
            r[mode+'_delta'] = r[mode+'_profile']-r[mode+'_level']
        stats.append(r)
write('summary',stats)
