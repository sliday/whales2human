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
    with (here/f'id-audioblindspan-{key}.csv').open('w',newline='') as f:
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
methods = ('original','whole','center','oracle')
features,picks,diagnostics = {},{},{}
for i in sorted(inventory):
    x = read_pcm(str(paths[i]))[0][:,0].astype(float)
    ref = marks[i]
    assert len(ref)==5 and min(np.diff(ref))>=486
    features[i,'original'] = measure(x,ref)
    if i not in queries:
        continue
    y = abs(sosfiltfilt(sos,x))
    maxima = find_peaks(y)[0]
    lo,hi = ref[0]-1103,ref[-1]+1103
    assert 0<=lo<hi<len(x)
    width = hi-lo+1
    start = (len(x)-width)//2
    for mode,left,right in [('whole',0,len(x)-1),('center',start,start+width-1),('oracle',lo,hi)]:
        pick = detect(y,maxima,left,right)
        # Independent greedy verification by repeated suppression.
        valid = maxima[(maxima>=left)&(maxima<=right)]
        check = []
        while len(valid) and len(check)<5:
            t = valid[np.argmax(y[valid])]
            check.append(t)
            valid = valid[abs(valid-t)>441]
        assert sorted(check)==pick
        if mode=='whole':
            assert pick==list(map(int,inventory[i]['samples'].split()))
        picks[i,mode] = pick
        features[i,mode] = measure(x,pick)
    for mode in methods[1:]:
        pick = picks[i,mode]
        extra = [t for t in pick if min(abs(t-u) for u in ref)>88]
        matched = len(pick)-len(extra)
        assert matched==sum(any(abs(t-u)<=88 for t in pick) for u in ref)
        diagnostics[i,mode] = dict(picks=len(pick),matched=matched,complete=int(matched==5),
             extra=len(extra),before=sum(t<ref[0] for t in extra),after=sum(t>ref[-1] for t in extra),
             inside=sum(ref[0]<t<ref[-1] for t in extra),outside_guard=sum(t<lo or t>hi for t in extra),
             different_start=int(start!=lo),shift_samples=abs(start-lo),changed=int(pick!=picks[i,'whole']),diff_oracle=int(pick!=picks[i,'oracle']),
             refused=int(features[i,mode] is None))
coverage,summary = [],[]
for panel in ('screen','unmixed'):
    rows = [r for r in trials if r['panel']==panel]
    group = [tuple(int(r[k]) for k in roles) for r in rows]
    assert len(group)==(2656 if panel=='screen' else 109)
    z = np.zeros((len(group),4,2))
    supported = np.ones(len(group),dtype=bool)
    for j,(q,a,b) in enumerate(group):
        for m,mode in enumerate(methods):
            if features[q,mode] is None:
                supported[j] = False
                continue
            z[j,m] = scores(features[q,mode],features[a,'original'],features[b,'original'])
            if m<2:
                column = 'original' if m==0 else 'blind'
                assert list(z[j,m])==[float(rows[j][column+'_'+metric]) for metric in ('lag','profile')]
    for d in ['all']+sorted({meta[q]['day'] for q,a,b in group}):
        ix = [i for i,(q,a,b) in enumerate(group) if d=='all' or d==meta[q]['day']]
        unique = {group[i][0] for i in ix}
        for mode in methods[1:]:
            g = [diagnostics[q,mode] for q in unique]
            coverage.append(dict(panel=panel,day=d,mode=mode,queries=len(unique),
                                 **{k:sum(r[k] for r in g) for k in g[0]}))
        for support in ('all','common'):
            subset = [i for i in ix if support=='all' or supported[i]]
            if not subset:
                continue
            w = weights([group[i] for i in subset])
            for j,metric in enumerate(('lag','profile')):
                for m,mode in enumerate(methods):
                    credit = z[subset,m,j]
                    line = dict(panel=panel,day=d,support=support,mode=mode,metric=metric,
                                n=len(subset),credit=w@credit)
                    for h,baseline in enumerate(methods[:3]):
                        diff = credit-z[subset,h,j]
                        line[baseline+'_gain'] = w@np.maximum(diff,0)
                        line[baseline+'_loss'] = w@np.maximum(-diff,0)
                        line[baseline+'_changed'] = int(np.sum(diff!=0))
                    summary.append(line)
write('coverage',coverage)
write('scores',summary)
