"""Historical tempo ranges and fixed acoustic ranks for five-peak search."""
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
    with (here/f'id-audioguardoverlap-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


from itertools import combinations
from decimal import Decimal as D, ROUND_CEILING, ROUND_FLOOR
from datetime import datetime
anchors = read(here/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
paths = {str(i):Path(sys.argv[1])/f'S07/{i}.wav' for i in range(1,363)}
assert sha256(b''.join(sha256(p.read_bytes()).digest() for p in paths.values())).hexdigest()=='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3'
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
            if len(picks)==15:
                break
    return picks


def measure(x,times):
    if not times:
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


work = Path(sys.argv[1])


def study(key,name,digest):
    return read((work if key=='audiorhythmguard' else here)/f'id-{key}-{name}.csv',digest)


slots = study('audiopeakcut','slots','2db73a304050460a87541c3831e0a58067de09961b409705ac3b7e946ece22f3')
frozen = {r['clip']:r for r in study('audiorhythmguard','clips',
          'b9d20ec951739b53e89ca8151c95980d4e40aed8e8ab13a474cc4b5a73ac7694') if r['method']=='intervals'}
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


def ids(r):
    return r['clip'],*r['pair'].split()


available = [r for r in slots if int(r['available'])]
clips = sorted({i for r in available for i in ids(r)},key=int)
values = {}
cuts, audio = {}, {}
targets = ("237","238","239","240","256","257")
for i in clips:
    d = meta[i]['day']
    line = int(meta[i]['line'])
    assert line not in bad and days[line]==d and line in history
    pool = [j for j in history if days[j]<d]
    prior = [j for j in pool if j not in bad]
    assert limits(pool)==limits(prior)
    x = read_pcm(str(paths[i]))[0][:,0].astype(float)
    marks = [int(a['local']) for a in anchors if a['clip']==i]
    picks = detect(x)
    assert len(picks)==15
    values[i,'marked'] = measure(x,marks)[0]
    h = measure(x,sorted(picks[:5]))
    values[i,'height'] = h[0] if h else 'cut'
    reason = 'no_history'
    feasible = 0
    if prior:
        lo,hi = limits(prior)
        rank = {t:j+1 for j,t in enumerate(picks)}
        valid = []
        for seq in combinations(sorted(picks),5):
            timing = [seq[-1]-seq[0],*np.diff(seq)]
            if all(a<=v<=b for a,v,b in zip(lo,timing,hi)):
                valid.append((sum(rank[t] for t in seq),seq))
        feasible = len(valid)
        ts = min(valid)[1] if valid else ()
        if i in frozen:
            assert list(ts)==list(map(int,frozen[i]['samples'].split()))
        g = measure(x,ts)
        reason = 'ok' if g else 'cut' if ts else 'infeasible'
    values[i,'guard'] = g[0] if reason=='ok' else reason


    if i in targets:
        cuts[i] = dict(height=set(picks[:5]),guard=set(ts),marked=set(marks))
        audio[i] = x
        assert all(len(s)==5 for s in cuts[i].values())

from itertools import product
from functools import lru_cache

old = {(r['clip'],r['pair']):r for r in study('audioguardreject','trials',
       '117cbaaf18845fcb1ee314a1d07256716f9105911566f2fea5d9d6a8a50cba44')
       if r['panel']=='duration' and r['arm']=='both'}
offset = {r['clip']:int(r['offset']) for r in anchors}
clock = {r['clip']:r['component'] for r in anchors}
overlaps,results = [],[]
rem = defaultdict(set)
methods = ['height','guard','marked']
for i,j in product(targets[:4],targets[4:]):
    if clock[i]!=clock[j]:
        assert meta[i]['component']!=meta[j]['component']
        continue
    a,b = offset[i],offset[j]
    hi = min(a+len(audio[i]),b+len(audio[j]))
    lo = max(a,b)
    if hi>lo:
        assert np.array_equal(audio[i][lo-a:hi-a],audio[j][lo-b:hi-b])
    for m,n in product(methods,repeat=2):
        delta = [abs(a+t-b-u) for t,u in product(cuts[i][m],cuts[j][n])]
        item = dict(hit=i,error=j,hit_method=m,error_method=n,pcm=max(0,hi-lo),
                    exact=delta.count(0),partial=sum(0<d<441 for d in delta),
                    shared_samples=sum(max(0,441-d) for d in delta))
        for q,p,f,g,k in ((i,j,m,n,'hit'),(j,i,n,m,'error')):
            touch = set()
            incrop = set()
            for t in cuts[q][f]:
                z = t+offset[q]-offset[p]
                if z+353>0 and z-88<len(audio[p]):
                    incrop.add(t)
                if any(abs(z-u)<441 for u in cuts[p][g]):
                    touch.add(t)
            assert touch<=incrop
            rem[q,f,'marked' if g=='marked' else 'blind'].update(touch)
            rem[q,f,'crop'].update(incrop)
            item[k+'_crop'] = len(incrop)
            item[k+'_matched'] = ' '.join(str(sorted(cuts[q][f]).index(t)+1) for t in sorted(touch))
        overlaps.append(item)
write('overlap',overlaps)


@lru_cache(None)
def peak(q,s):
    return int(measure(audio[q],sorted(s))[0]) if s else None


def options(s,z):
    return list(combinations(sorted(s),len(s&z)))


def tally(q,method,keepers):
    def issue(m):
        v = peak(q,frozenset(keepers[m]))
        if v is None or any(isinstance(values[i,m],str) for i in (a,b)):
            return ''
        l,r = abs(v-values[a,m]),abs(v-values[b,m])
        return '' if l==r or -min(l,r)<float(row['peak_cut']) else (a if l<r else b)
    votes,base = {},{}
    for row in gallery:
        _,a,b = ids(row)
        prev = old[q,row['pair']]
        if method=='agreement':
            w = issue('height')
            w = w if w==issue('guard') else ''
            was = prev['height_offer'] if prev['height_offer']==prev['guard_offer'] else ''
        else:
            w = issue(method)
            was = prev[method+'_offer']
        votes[row['pair']] = w
        base[row['pair']] = was
    names = {p:meta[w]['label'] if w else '' for p,w in votes.items()}
    distinct = {meta[w]['component'] for w in votes.values() if w}
    choices = set(names.values())-{''}
    group = next(iter(choices)) if len(choices)==1 and len(distinct)>=2 else ''
    return dict(original=sum(bool(v) for v in base.values()),
                retained=sum(bool(v) and names[p]==v for p,v in base.items()),
                switched=sum(bool(v and names[p]) and names[p]!=v for p,v in base.items()),
                new=sum(bool(v) and not base[p] for p,v in names.items()),
                issues=sum(bool(v) for v in names.values()),
                hits=sum(v==meta[q]['label'] for v in names.values()),
                confirmed5560=int(group=='5560'),confirmed5130=int(group=='5130'))


for q in targets:
    gallery = [r for r in available if r['panel']=='duration' and r['clip']==q and
               r['earlier']=='2005-02-01' and {meta[i]['label'] for i in r['pair'].split()}=={'5130','5560'}]
    h,g,m = (cuts[q][k] for k in methods)
    for rule in ('none','blind','marked','crop'):
        keep = {k:cuts[q][k]-rem[q,k,rule] for k in methods}
        both,ho,go = h&g,h-g,g-h
        assert keep['height']&both==keep['guard']&both
        subsets = [dict(height=set(x+y),guard=set(x+z))
                   for x,y,z in product(options(both,keep['height']),options(ho,keep['height']),options(go,keep['guard']))]
        marked = [dict(marked=set(x)) for x in options(m,keep['marked'])]
        for method in methods+['agreement']:
            sims = marked if method=='marked' else subsets
            actual = tally(q,method,keep)
            if rule=='none':
                assert actual['original']==actual['retained']==actual['issues']
            trials = [tally(q,method,s) for s in sims]
            rec = dict(clip=q,method=method,remove=rule,slots=len(gallery),controls=len(sims))
            for k in ([method] if method!='agreement' else methods[:2]):
                rec[k+'_kept'] = len(keep[k])
                rec[k+'_lag'] = peak(q,frozenset(keep[k]))
            for k,v in actual.items():
                rec[k] = v
                rec[k+'_mean'] = sum(t[k] for t in trials)/len(trials)
            results.append(rec)
write('summary',[{k:r.get(k,'') for k in dict.fromkeys(k for row in results for k in row)} for r in results])

# Post-score cross-check at exactly identical reference pairs.
for i,j in [('237','256'),('238','257')]:
    def wins(q):
        return {p for (clip,p),r in old.items() if clip==q and r['height_offer']==r['guard_offer']=='5560'}
    assert wins(j)<=wins(i)
    for k in ('height','guard'):
        assert sorted(t+offset[i] for t in cuts[i][k])==sorted(t+offset[j] for t in cuts[j][k])
        for t,u in zip(sorted(cuts[i][k]),sorted(cuts[j][k])):
            assert np.array_equal(audio[i][t-88:t+353],audio[j][u-88:u+353])
