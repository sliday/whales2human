"""Blind selection inside pre-cut files with frozen five-click trials."""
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
    with (here/f'id-audioblindpulse-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


source = read(Path(sys.argv[2]),'0577b6c6125720a7870f119520cc6578798a120e04d190298ebc6c2a0d6008fd')
screen = read(Path(sys.argv[3]),'ceda78799c10096e0b46d2cd72505e86df4b8a5ae3fc52bf4485824325e4a427')
meta = {r['clip']:r for r in read(Path(sys.argv[4]),'9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')}
clean = {r['clip'] for r in screen if r['keep']=='1'}
features = {r['clip']:r for r in read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')}
anchors = read(here/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
paths = {str(i):Path(sys.argv[1])/f'S07/{i}.wav' for i in range(1,363)}
assert sha256(b''.join(sha256(p.read_bytes()).digest() for p in paths.values())).hexdigest()=='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3'
roles = ('query','same','rival')
panel = [r for r in source if {r[k] for k in roles}<=clean]
assert len(panel)==2656 and sum(r['mixed']=='0' for r in panel)==109
sos = butter(4,(3000,20000),btype='bandpass',fs=44100,output='sos')
lags = np.arange(89,221)
bins = np.flatnonzero(np.diff(lags*10000//44100,prepend=-1))


def detect(x):
    y = abs(sosfiltfilt(sos,x))
    candidates = find_peaks(y)[0]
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


def clipped(x,times):
    return sum(np.any((v<=-32768)|(v>=32767)) for t in times
               if len(v:=x[max(t-88,0):t+353]))


values,inventory = {},{}
for i in sorted({r[k] for r in panel for k in roles},key=int):
    pcm,rate = read_pcm(str(paths[i]))
    assert rate==44100 and pcm.shape[1]==1
    x = pcm[:,0].astype(float)
    picks = detect(x)
    values[i,'blind'] = measure(x,picks)
    own = [a for a in anchors if a['clip']==i]
    times = sorted(int(a['local']) for a in own)
    assert len(times)==5 and min(np.diff(times))>=486
    matches = {t:u for t in times for u in picks if abs(t-u)<=88}
    assert len(set(matches.values()))==len(matches)
    others = [int(a['local'])+int(a['offset'])-int(own[0]['offset']) for a in anchors
              if a['component']==own[0]['component'] and a['clip']!=i]
    extra = set(picks)-set(matches.values())
    nearby = sum(any(abs(t-u)<=88 for t in others) for u in extra)
    values[i,'original'] = measure(x,times)
    values[i,'jitter'] = measure(x,[matches.get(t,t) for t in times])
    base = values[i,'original']
    assert base[0]==float(features[i]['x39'])
    np.testing.assert_allclose(base[2],[float(features[i][f'x{k}']) for k in range(9,39)],atol=1e-12,rtol=0)
    inventory[i] = dict(clip=i,day=meta[i]['day'],picked=len(picks),matched=len(matches),
                        complete=int(len(matches)==5),nearby=nearby,unlinked=len(extra)-nearby,
                        refused=int(values[i,'blind'] is None),clipped=clipped(x,picks),
                        original_clipped=clipped(x,times),samples=' '.join(map(str,picks)))
write('clips',list(inventory.values()))


def credit(d):
    return .5 if abs(d)<=1e-12 else int(d>0)


def score(r,changed,mode):
    vectors = [values[r[k],mode if k in changed else 'original'] for k in roles]
    if None in vectors:
        return None
    q,a,b = vectors
    return (credit(abs(q[0]-b[0])-abs(q[0]-a[0])),credit(q[1]@(a[1]-b[1])))


def avg(group,keys=('day','name','query',('earlier','other'))):
    if not keys:
        return np.mean([r['scores'] for r in group],axis=0)
    cells = defaultdict(list)
    for r in group:
        k = keys[0]
        cells[r[k] if isinstance(k,str) else tuple(r[j] for j in k)].append(r)
    return np.mean([avg(g,keys[1:]) for g in cells.values()],axis=0)


metrics = ('lag','profile')
coverage,summary,results = [],[],[]
for tag,subset in [('screen',panel),('unmixed',[r for r in panel if r['mixed']=='0'])]:
    for arm,changed in [('query',roles[:1]),('reference',roles[1:]),('both',roles)]:
        ids = sorted({r[k] for r in subset for k in changed})
        for d in ['all']+sorted({meta[i]['day'] for i in ids}):
            clips = [inventory[i] for i in ids if d=='all' or meta[i]['day']==d]
            coverage.append(dict(panel=tag,arm=arm,day=d,clips=len(clips),
                                 **{k:sum(r[k] for r in clips) for k in list(clips[0])[2:-1]}))
        tested = []
        for r in subset:
            orig,jitter,blind = [score(r,changed,m) for m in ('original','jitter','blind')]
            assert orig[1]==float(r['profile']) and jitter is not None
            complete = all(inventory[r[k]]['complete'] for k in changed)
            if complete:
                assert jitter==blind
            if blind is not None:
                tested.append(dict(r,complete=complete,scores=[orig,jitter,blind]))
            results.append(dict(panel=tag,arm=arm,**{k:r[k] for k in roles},complete=int(complete),
                                **{m+'_'+k:v[j] if v else '' for m,v in zip(('original','jitter','blind'),(orig,jitter,blind))
                                   for j,k in enumerate(metrics)}))
        for cut,d in [('all',''),('complete',''),('incomplete','')]+[('day',d) for d in sorted({r['day'] for r in subset})]:
            group = [r for r in tested if cut=='all' or (cut=='day' and r['day']==d)
                     or (cut in ('complete','incomplete') and r['complete']==(cut=='complete'))]
            if not group:
                continue
            rates = avg(group)
            for j,k in enumerate(metrics):
                z = np.array([r['scores'] for r in group])[:,:,j]
                row = dict(panel=tag,arm=arm,cut=cut,day=d,metric=k,n=len(group),
                           queries=len({r['query'] for r in group}),
                           refused=sum(''==x['blind_lag'] and x['panel']==tag and x['arm']==arm and
                                       (cut=='all' or (cut=='day' and meta[x['query']]['day']==d)
                                        or (cut in ('complete','incomplete') and x['complete']==(cut=='complete'))) for x in results),
                           original=rates[0,j],jitter=rates[1,j],blind=rates[2,j])
                for s,t in enumerate(('timing','selection')):
                    delta = z[:,s+1]-z[:,s]
                    row[t+'_lost'] = -sum(delta[delta<0])
                    row[t+'_gained'] = sum(delta[delta>0])
                summary.append(row)
write('trials',results)
write('coverage',coverage)
write('summary',summary)
