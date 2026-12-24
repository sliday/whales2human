"""Search after removing shared waveform."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import sys
import numpy as np
from scipy.signal import butter,sosfiltfilt,find_peaks

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here/'s07-join-audit'))
from common import read_pcm


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-audioguardseparate-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


from itertools import combinations
from decimal import Decimal as D, ROUND_CEILING, ROUND_FLOOR
from datetime import datetime
paths = {str(i):Path(sys.argv[1])/f'S07/{i}.wav' for i in range(1,363)}
assert sha256(b''.join(sha256(p.read_bytes()).digest() for p in paths.values())).hexdigest()=='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3'
sos = butter(4,(3000,20000),btype='bandpass',fs=44100,output='sos')


def study(key,name,digest):
    return read((Path(sys.argv[1]) if key in ('audioscreen','audiolink','audiorhythmguard','audiorhythmtransfer','pcmshort','audioindependence') else here)/f'id-{key}-{name}.csv',digest)



meta = {r['clip']:r for r in read(Path(sys.argv[1])/'id-audioindependence-components.csv',
            '9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')}
dc = read(Path(sys.argv[1])/'S01/DominicaCodas.csv','53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45')
days = {}
history = {}
batches = defaultdict(list)
for line,r in enumerate(dc,2):
    date = datetime.strptime(r['Date'].replace('-','/'),'%d/%m/%Y').date().isoformat()
    days[line] = date
    n = int(r['nClicks'])
    gaps = tuple(D(r[f'ICI{k}']) for k in range(1,n))
    if n>=2:
        batches[date,n].append((line,gaps))
    if n==5 and r['CodaType']=='1+1+3' and min(gaps)>0 and D(r['Duration'])>0:
        history[line] = (D(r['Duration']),*gaps)
bad = set()
for batch in batches.values():
    for (i,g),(j,h) in combinations(batch,2):
        if all(abs(a-b)<D('.002') for a,b in zip(g,h)):
            bad.update((i,j))
assert len(bad)==861


def limits(pool):
    fields = list(zip(*(history[j] for j in pool)))
    lo = [int((min(col)*44100).to_integral_value(rounding=ROUND_CEILING)) for col in fields]
    hi = [int((max(col)*44100).to_integral_value(rounding=ROUND_FLOOR)) for col in fields]
    return lo,hi


pairs = [r for r in study('audioguardduplicate','pairs',
         'ea275032f87113bfa21e97bcde9ff28895e2cf7d808f48e7c29e6e8f5f96010b') if r['batch']=='wide']
ids = {r[k] for r in pairs for k in ('a','b')}
full = {r[k] for r in pairs if r['height']==r['guard']=='5' for k in ('a','b')}
focus = set('237 238 239 240 256 257 258 259'.split())
assert len(ids)==38 and len(full)==26 and focus<=full
anchors = read(here/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
audio = {i:read_pcm(str(paths[i]))[0][:,0] for i in paths}
masks = {(scope,i):np.zeros(len(audio[i]),bool) for scope in ('wide','archive') for i in ids}
edges = {tuple(sorted((r['a'],r['b']))):int(r['frames']) for r in pairs}
for r in study('pcmshort','all','c57f4055af1861fb04c3308a0aadb5bbc8d380bf89313ad462a2611cc0575940'):
    a,b = r['a'],r['b']
    u,v,n = [int(r[k]) for k in ('start_a','start_b','frames')]
    assert n>=64 and r['reverse']=='0' and np.ptp(audio[a][u:u+n])
    assert np.array_equal(audio[a][u:u+n],audio[b][v:v+n])
    key = tuple(sorted((a,b)))
    for i,t in ((a,u),(b,v)):
        if i in ids:
            masks['archive',i][t:t+n] = True
            if key in edges:
                masks['wide',i][t:t+n] = True
    if key in edges:
        edges[key]-=n
assert not any(edges.values())


def search(x,mask,marks,lo,hi):
    changes = np.diff(np.r_[0,(~mask).astype(int),0])
    segments = list(zip(np.where(changes==1)[0],np.where(changes==-1)[0]))
    permitted = np.zeros(len(x),bool)
    peaks = []
    for a,b in segments:
        if b-a<441:
            continue
        permitted[a+88:b-352] = True
        y = abs(sosfiltfilt(sos,x[a:b].astype(float)))
        for t in find_peaks(y)[0]:
            if 88<=t<=len(y)-353:
                peaks.append((-y[t],int(t+a)))
    centers = np.flatnonzero(permitted)
    capacity = 0
    prev = -442
    for t in centers:
        if t-prev>441:
            capacity+=1
            prev=t
    span = int(centers[-1]-centers[0]) if len(centers) else 0
    accessible = sum(permitted[t-88:t+89].any() for t in marks)
    exact = int(permitted[marks].sum())
    picks = []
    for _,t in sorted(peaks):
        if all(abs(t-u)>441 for u in picks) and np.ptp(x[t-88:t+353]):
            assert not mask[t-88:t+353].any()
            picks.append(t)
            if len(picks)==15:
                break
    def matched(seq):
        return sum(any(abs(t-u)<=88 for t in seq) for u in marks)
    height = picks[:5] if len(picks)>=5 else []
    rank = {t:j+1 for j,t in enumerate(picks)}
    valid = []
    for seq in combinations(sorted(picks),5):
        times = [seq[-1]-seq[0],*np.diff(seq)]
        if all(a<=v<=b for a,v,b in zip(lo,times,hi)):
            valid.append((sum(rank[t] for t in seq),seq))
    guard = min(valid)[1] if valid else []
    minimum = max(lo[0],sum(lo[1:]),442*4)
    # A gap between admissible centers larger than every historical ICI
    # cannot be crossed. Recompute the span on each side of such gaps.
    spans = [int(g[-1]-g[0]) for g in np.split(centers,np.flatnonzero(np.diff(centers)>max(hi[1:]))+1) if len(g)]
    reachable = max(spans,default=0)
    assert not guard or reachable>=minimum
    assert matched(picks)<=accessible
    return dict(frames=len(x),left=int((~mask).sum()),segments=len(segments),span=span,
                min_duration=lo[0],min_gap_sum=sum(lo[1:]),required=minimum,span_ok=int(span>=minimum),
                lengths=' '.join(str(b-a) for a,b in segments),max_gap=max(hi[1:]),
                reachable=reachable,connected_ok=int(reachable>=minimum),
                capacity=capacity,space5=int(capacity>=5),exact=exact,accessible=int(accessible),
                all_accessible=int(accessible==5),picks=len(picks),pool_marks=matched(picks),
                pool_full=int(matched(picks)==5),height_ok=int(bool(height)),height_marks=matched(height),
                height_full=int(matched(height)==5),feasible=len(valid),guard_ok=int(bool(guard)),
                guard_marks=matched(guard),guard_full=int(matched(guard)==5))


rows = []
for i in sorted(ids):
    d = meta[i]['day']
    prior = [j for j in history if j not in bad and days[j]<d]
    lo,hi = limits(prior)
    marks = sorted(int(r['local']) for r in anchors if r['clip']==i)
    assert len(marks)==5 and min(marks)>=88 and max(marks)+353<=len(audio[i])
    for scope in ('wide','archive'):
        mask = masks[scope,i]
        for mode,removed in [('shared',mask),('opposite',mask[::-1])]:
            result = search(audio[i],removed,marks,lo,hi)
            rows.append(dict(clip=i,day=d,scope=scope,mode=mode,full=int(i in full),
                             focus=int(i in focus),**result))
write('clips',rows)
summary = []
for scope in ('wide','archive'):
    for mode in ('shared','opposite'):
        for panel,subset in [('any',ids),('five',full),('focus',focus)]:
            group = [r for r in rows if r['clip'] in subset and r['scope']==scope and r['mode']==mode]
            for d in ['all',*sorted({r['day'] for r in group})]:
                g = [r for r in group if d in ('all',r['day'])]
                sums = {k:sum(r[k] for r in g) for k in ('frames','left','span_ok','connected_ok','space5','exact',
                        'accessible','all_accessible','pool_marks','pool_full','height_ok','height_marks',
                        'height_full','guard_ok','guard_marks','guard_full')}
                summary.append(dict(scope=scope,mode=mode,panel=panel,day=d,n=len(g),
                                    smallest=min(r['left'] for r in g),largest=max(r['left'] for r in g),
                                    **sums))
write('summary',summary)
