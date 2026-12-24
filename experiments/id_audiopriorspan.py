"""Blind selection inside pre-cut files with frozen five-click trials."""
from collections import defaultdict, Counter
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
    with (here/f'id-audiopriorspan-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


root = Path(sys.argv[1])
def study(key,name,digest):
    return read(here/f'id-{key}-{name}.csv',digest)


inventory = {int(r['clip']):r for r in study('audioblindpulse','clips','e5af30e8fdb84941e73f77712502a23655f516d2632396ed901377cf9cad79d5')}
trials = study('audioblindpulse','trials','5e3bca5a08689d61857700e24e0d3112a007dfe8a3dbaaab0be2f77f99a6e8fc')
meta = {int(r['clip']):r for r in read(root/'id-audioindependence-components.csv',
            '9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')}
anchors = read(here/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
paths = {i:Path(sys.argv[1])/f'S07/{i}.wav' for i in range(1,363)}
assert sha256(b''.join(sha256(p.read_bytes()).digest() for p in paths.values())).hexdigest()=='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3'
roles = ('query','same','rival')
sos = butter(4,(3000,20000),btype='bandpass',fs=44100,output='sos')
lags = np.arange(89,221)
bins = np.flatnonzero(np.diff(lags*10000//44100,prepend=-1))


def detect(y,maxima,lo,hi):
    candidates = maxima[(maxima>=lo)&(maxima<=hi)]
    picks = []
    for t in candidates[np.argsort(-y[candidates],kind='stable')]:
        if all(abs(t-u)>441 for u in picks):
            picks.append(int(t))
            if len(picks)==5:
                break
    return sorted(picks)


def measure(x,times):
    if len(times)!=5:
        return None
    curves = []
    for t in times:
        if t<88 or t+353>len(x):
            return None
        v = x[t-88:t+353]
        u = v-v.mean()
        ac = np.correlate(u,u,'full')[440:]
        if not ac[0]:
            return None
        curves.append(abs(ac[lags])/ac[0])
    curve = np.mean(curves,axis=0)
    profile = np.maximum.reduceat(curve,bins)
    if not np.linalg.norm(profile):
        return None
    return lags[curve.argmax()],profile/np.linalg.norm(profile),profile



def scores(q,a,b):
    def credit(d):
        return .5 if abs(d)<=1e-12 else int(d>0)
    return np.array([credit(abs(q[0]-b[0])-abs(q[0]-a[0])),credit(q[1]@(a[1]-b[1]))])


def weights(group):
    paths = [(meta[q]['day'],meta[q]['label'],q,(meta[a]['day'],meta[b]['label'])) for q,a,b in group]
    widths = Counter(paths)
    for n in range(4):
        counts = Counter(k[:n] for k in {v[:n+1] for v in paths})
        for k in widths:
            widths[k] *= counts[k[:n]]
    w = np.array([1/widths[k] for k in paths])
    assert abs(sum(w)-1)<1e-10
    return w


marks = defaultdict(list)
for r in anchors:
    marks[int(r['clip'])].append(int(r['local']))
trials = [r for r in trials if r['arm']=='query']
queries = {int(r['query']) for r in trials}
assert len(queries)==43
from decimal import Decimal, ROUND_HALF_UP
from statistics import median,mean

dc = dict(enumerate(read(root/'S01/DominicaCodas.csv',
            '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'),2))
screen = study('audioscreen','clips','ceda78799c10096e0b46d2cd72505e86df4b8a5ae3fc52bf4485824325e4a427')
clean = {int(r['clip']) for r in screen if r['keep']=='1'}
catalogue = {i:dc[int(r['line'])] for i,r in meta.items()}
history = {i:Decimal(r['Duration']) for i,r in catalogue.items()
           if i in clean and r['CodaType']=='1+1+3' and int(r['nClicks'])==5}


def regions(y,maxima,width):
    # For a fixed selected prefix, take the highest available next
    # peak on its interval of valid starts, then recurse on the rest.
    ranked = maxima[np.argsort(-y[maxima],kind='stable')]
    stack = [(0,len(y)-width,(),0)]
    while stack:
        left,right,picks,j = stack.pop()
        if len(picks)==5:
            yield left,right,tuple(sorted(picks))
            continue
        while j<len(ranked):
            t = int(ranked[j])
            j += 1
            lo,hi = max(left,t-width+1),min(right,t)
            if lo>hi or any(abs(t-u)<=441 for u in picks):
                continue
            if left<lo:
                stack.append((left,lo-1,picks,j))
            if right>hi:
                stack.append((hi+1,right,picks,j))
            stack.append((lo,hi,picks+(t,),j))
            break
        else:
            yield left,right,tuple(sorted(picks))


methods = ('whole','oracle','prior','random')
original,options,diagnostic = {},{},{}
for i in sorted(inventory):
    x = read_pcm(str(paths[i]))[0][:,0].astype(float)
    ref = marks[i]
    original[i] = measure(x,ref)
    if i not in queries:
        continue
    day = meta[i]['day']
    prior = [d for j,d in history.items() if meta[j]['day']<day]
    width = int((median(prior)*44100).to_integral_value(rounding=ROUND_HALF_UP))+2207 if prior else None
    y = abs(sosfiltfilt(sos,x))
    maxima = find_peaks(y)[0]
    starts = len(x)-width+1 if width else 0
    sides = {'whole':[(0,len(x)-1)],'oracle':[(ref[0]-1103,ref[-1]+1103)]}
    if starts>0:
        center = (starts-1)//2
        sides['prior'] = [(center,center+width-1)]
    for mode in methods:
        options[i,mode] = []
        common = dict(clip=i,day=day,mode=mode,history=len(prior),width=width,
                      offset=abs(ref[0]+ref[-1]-len(x)+1)/2,
                      length_match=int(abs(Decimal(len(x))-(Decimal(catalogue[i]['Duration'])+1)*44100)<=1))
        if mode in ('random','prior') and starts<1:
            diagnostic[i,mode] = dict(common,positions=0,contains=0,matched=0,complete=0,refused=1)
            continue
        counts = Counter()
        if mode=='random':
            total = starts
            segments = sorted(regions(y,maxima,width))
            assert segments[0][0]==0 and segments[-1][1]==total-1
            assert all(a[1]+1==b[0] for a,b in zip(segments,segments[1:]))
            for lo,hi,pick in segments:
                counts[pick] += hi-lo+1
                for start in {lo,hi}:
                    assert pick==tuple(detect(y,maxima,start,start+width-1))
            span = max(0,min(total-1,ref[0])-max(0,ref[-1]-width+1)+1)
        else:
            total = 1
            left,right = sides[mode][0]
            span = int(left<=ref[0] and ref[-1]<=right)
            pick = tuple(detect(y,maxima,left,right))
            if mode=='whole':
                assert list(pick)==list(map(int,inventory[i]['samples'].split()))
            counts[pick] = 1
        assert sum(counts.values())==total
        matched = complete = refused = 0
        for pick,n in counts.items():
            f = measure(x,pick)
            found = sum(any(abs(t-u)<=88 for t in pick) for u in ref)
            matched += n*found
            complete += n*(found==5)
            refused += n*(f is None)
            if f is not None:
                options[i,mode].append((n/total,f))
        diagnostic[i,mode] = dict(common,positions=total,contains=span/total,matched=matched/total,
                                  complete=complete/total,refused=refused/total)
write('clips',list(diagnostic.values()))
summary = []
for panel in ('screen','unmixed'):
    rows = [r for r in trials if r['panel']==panel]
    group = [tuple(int(r[k]) for k in roles) for r in rows]
    dates = sorted({meta[q]['day'] for q,a,b in group})
    for mode in methods:
        scores_all = []
        for r,(q,a,b) in zip(rows,group):
            z = sum((p*scores(f,original[a],original[b]) for p,f in options[q,mode]),start=np.zeros(2))
            if mode=='whole':
                assert list(z)==[float(r['blind_'+k]) for k in ('lag','profile')]
            scores_all.append(z)
        all_dates = sorted({meta[i]['day'] for t in group for i in t})
        for cut,d in [('all','')]+[(k,v) for k in ('day','drop_day') for v in dates]+[('drop_any',v) for v in all_dates]:
            ix = [j for j,(q,a,b) in enumerate(group) if not d or (cut=='day' and meta[q]['day']==d)
                  or (cut=='drop_day' and meta[q]['day']!=d)
                  or (cut=='drop_any' and d not in (meta[q]['day'],meta[a]['day']))]
            clips = sorted({group[j][0] for j in ix})
            info = [diagnostic[i,mode] for i in clips]
            score = weights([group[j] for j in ix])@np.array(scores_all)[ix]
            summary.append(dict(panel=panel,cut=cut,value=d,mode=mode,n=len(ix),queries=len(clips),
                                lag=score[0],profile=score[1],mean_offset=mean(r['offset'] for r in info),
                                **{k:sum(r[k] for r in info) for k in ('contains','matched','complete','refused','length_match')}))
write('summary',summary)
