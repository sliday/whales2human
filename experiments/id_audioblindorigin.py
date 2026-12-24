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
    with (here/f'id-audioblindorigin-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


root = Path(sys.argv[1])
def study(key,name,digest):
    return read((here if key=='audioblindpulse' else root)/f'id-{key}-{name}.csv',digest)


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



from common import load_dc,load_map,clip_detections,pattern,match_counts
def optima(t,p):
    offsets = np.arange(.495,.505125,.00025)
    scores = [(int(h),s,o) for s in (.99,1.,1.01)
              for h,o in zip(match_counts(t,p*s,offsets,.002),offsets)]
    best = max(scores)
    for h,s,o in sorted(scores,reverse=True):
        if h<best[0]:
            break
        q = s*p+o
        nearest = np.array([t[np.argmin(abs(t-x))] for x in q])
        m = tuple(int(round(u*44100)) for u,v in zip(nearest,q) if abs(u-v)<=.002)
        assert len(set(m))==h
        yield m


audit = here/'s07-join-audit'
assert sha256((audit/'common.py').read_bytes()).hexdigest()=='016eb68df012dbc0cf32c306db93cefe301ee446019d4c6d47e1b59a10e4c7b6'
assert sha256((audit/'clip-rows.csv').read_bytes()).hexdigest()=='32e6191d3bbe28b43680dcec09abe1e69843de86059a2cb1be63a83ea081ba55'
assert sha256((root/'S01/DominicaCodas.csv').read_bytes()).hexdigest()=='53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'
dc,loc = load_dc(root/'S01/DominicaCodas.csv'),load_map()
audio = {i:read_pcm(str(p))[0][:,0] for i,p in paths.items()}
graph = defaultdict(list)
for r in study('pcmshort','all','c57f4055af1861fb04c3308a0aadb5bbc8d380bf89313ad462a2611cc0575940'):
    a,b,u,v,n = [int(r[k]) for k in ('a','b','start_a','start_b','frames')]
    assert np.array_equal(audio[a][u:u+n],audio[b][v:v+n]) and n>=64
    graph[a].append((b,u-v))
    graph[b].append((a,v-u))
offset,block = {},{}
for i in paths:
    if i in block:
        continue
    stack = [(i,0)]
    while stack:
        j,t = stack.pop()
        if j in block:
            assert block[j]==i and offset[j]==t
            continue
        block[j],offset[j] = i,t
        stack.extend((k,t+s) for k,s in graph[j])
marks,sets,prior = defaultdict(list),{},defaultdict(list)
for r in anchors:
    marks[int(r['clip'])].append(int(r['local']))
for r in study('markambiguity','sets','b549866f27807613b126f7af78eb258afbb83232ff4ac841ba0be1724c1f34da'):
    prior[int(r['clip'])].append(tuple(map(int,r['samples'].split('|'))))
for i in paths:
    if i not in meta and block[i] not in {block[j] for j in inventory}:
        continue
    row = dc[loc[i]]
    sets[i] = []
    if row['ok']:
        detections = np.sort(clip_detections(str(paths[i]))[2][0])
        if len(detections):
            sets[i] = list(dict.fromkeys(optima(detections,pattern(row['ici']))))
    if i in meta:
        assert sets[i]==prior[i] and sets[i][0]==tuple(marks[i])
print('All relevant sets',len(sets),'invalid',sum(not x for x in sets.values()))
def link(i,p,tolerance):
    possible,always = set(),set()
    for j in sets:
        if block[j]!=block[i]:
            continue
        def matches(t):
            shift = offset[j]+t-offset[i]
            if abs(shift-p)>tolerance:
                return False
            lo,hi = max(p,shift)-88,min(p,shift)+353
            assert np.array_equal(audio[i][lo:hi],audio[j][lo+t-shift:hi+t-shift])
            return True

        hits = [any(matches(t) for t in s) for s in sets[j]]
        if any(hits):
            possible.add(j)
        if all(hits):
            always.add(j)
    uncertain = {j for j in possible if j not in meta or j in (171,190)}
    same = {j for j in possible-uncertain-{i} if meta[j]['label']==meta[i]['label']}
    other = possible-uncertain-same-{i}
    tag = ('robust' if len(other)==1 and possible==other==always else
           'ambiguous' if possible else 'unlinked')
    return dict(tag=tag,linked_clip=next(iter(other)) if tag=='robust' else '',own=int(i in possible),other=int(bool(other)),same=int(bool(same)),
                uncertain=int(bool(uncertain)),variable=int(possible!=always),
                multiple=int(len(possible)>1))


tols = {'exact':0,'near':88,'window':440}
values,extras,links,repairs = {},{},{},{}
for i,r in inventory.items():
    x = audio[i].astype(float)
    pick = detect(x)
    assert pick==list(map(int,r['samples'].split()))
    matches = {t:u for t in marks[i] for u in pick if abs(t-u)<=88}
    extras[i] = sorted(set(pick)-set(matches.values()))
    missing = sorted(set(marks[i])-set(matches))
    assert len(extras[i])==len(missing)==5-int(r['matched'])
    values[i,'original'] = measure(x,marks[i])
    values[i,'jitter'] = measure(x,[matches.get(t,t) for t in marks[i]])
    values[i,'blind'] = measure(x,pick)
    for p in extras[i]:
        for k,tol in tols.items():
            links[i,p,k] = link(i,p,tol)
        repairs[i,p] = [measure(x,sorted(set(pick)-{p}|{m})) for m in missing]
        assert all(z is not None for z in repairs[i,p])
# Independent original-mark check using only #2144 clock offsets.
clock = {int(r['clip']):(r['component'],int(r['offset'])) for r in anchors}
auditrows = []
for i in inventory:
    picks = detect(audio[i].astype(float))
    old = 0
    for p in extras[i]:
        original = any(j!=i and clock[i][0]==clock[j][0] and
                       abs(p+clock[i][1]-m-clock[j][1])<=88 for j in marks for m in marks[j])
        old += int(original)
        auditrows.append(dict(clip=i,pick_order=picks.index(p)+1,original_near=int(original),
                              exact=links[i,p,'exact']['tag'],window=links[i,p,'window']['tag'],
                              **links[i,p,'near']))
    assert old==int(inventory[i]['nearby'])
write('picks',auditrows)
from collections import Counter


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


coverage,summary,changes = [],[],[]
for panel in ('screen','unmixed'):
    for arm,roles_changed in [('query',[0]),('reference',[1,2]),('both',[0,1,2])]:
        rows = [r for r in trials if r['panel']==panel and r['arm']==arm]
        group = [tuple(int(r[k]) for k in roles) for r in rows]
        w = weights(group)
        ids = sorted({t[j] for t in group for j in roles_changed})
        for definition in tols:
            for d in ['all']+sorted({meta[i]['day'] for i in ids}):
                candidates = [(i,p) for i in ids for p in extras[i] if d=='all' or meta[i]['day']==d]
                for tag in ('robust','ambiguous','unlinked'):
                    sel = [(i,p) for i,p in candidates if links[i,p,definition]['tag']==tag]
                    coverage.append(dict(panel=panel,arm=arm,definition=definition,day=d,tag=tag,
                                         total=len(candidates),picks=len(sel),clips=len({i for i,p in sel}),
                                         windows=len({(block[i],offset[i]+p) for i,p in sel}),
                                         days=len({meta[i]['day'] for i,p in sel}),
                                         **{key:sum(links[i,p,definition][key] for i,p in sel)
                                            for key in ('own','same','other','uncertain','variable','multiple')}))
        delta,classes,swaps = [],defaultdict(list),defaultdict(list)
        for t,r in zip(group,rows):
            vec = {}
            for mode in ('original','jitter','blind'):
                vec[mode] = scores(*(values[i,mode if j in roles_changed else 'original'] for j,i in enumerate(t)))
                assert list(vec[mode])==[float(r[mode+'_'+k]) for k in ('lag','profile')]
            delta.append(vec['blind']-vec['jitter'])
            for definition in tols:
                tags = {links[t[j],p,definition]['tag'] for j in roles_changed for p in extras[t[j]]}
                classes[definition].append(next((k for k in ('robust','ambiguous','unlinked') if k in tags),'complete'))
            if arm=='query':
                q,a,b = t
                for p in extras[q]:
                    repair = np.array([scores(v,values[a,'original'],values[b,'original']) for v in repairs[q,p]])
                    swaps[links[q,p,'near']['tag']].append((len(delta)-1,repair-vec['blind']))
        delta = np.array(delta)
        for definition in tols:
            for tag in sorted(set(classes[definition])):
                ix = np.flatnonzero(np.array(classes[definition])==tag)
                for j,k in enumerate(('lag','profile')):
                    loss = np.maximum(0,-delta[ix,j])
                    gain = np.maximum(0,delta[ix,j])
                    summary.append(dict(panel=panel,arm=arm,definition=definition,tag=tag,metric=k,n=len(ix),
                                        queries=len({group[z][0] for z in ix}),mass=sum(w[ix]),
                                        lost=sum(loss),gained=sum(gain),loss_weight=w[ix]@loss,gain_weight=w[ix]@gain))
        for tag,items in swaps.items():
            for j,k in enumerate(('lag','profile')):
                for d in ['all']+sorted({meta[group[z][0]]['day'] for z,_ in items}):
                    subset = [(z,x[:,j]) for z,x in items if d=='all' or meta[group[z][0]]['day']==d]
                    weight = np.array([w[z]/len(extras[group[z][0]]) for z,x in subset])
                    gains = np.array([np.maximum(0,x).mean() for z,x in subset])
                    losses = np.array([np.maximum(0,-x).mean() for z,x in subset])
                    changes.append(dict(panel=panel,day=d,tag=tag,metric=k,trials=len({z for z,x in subset}),
                                        queries=len({group[z][0] for z,x in subset}),mass=sum(weight),
                                        gained=weight@gains,lost=weight@losses,net=weight@(gains-losses)))
write('coverage',coverage)
write('decisions',summary)
write('repairs',changes)
