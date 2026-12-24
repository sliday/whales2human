"""Remove only the companion condition under exact historical support."""
import csv
from collections import defaultdict
from decimal import Decimal
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
inputs = Path(sys.argv[1])


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def study(key,name,digest):
    return read((Path(sys.argv[1]) if key in ('audioscreen','audiolink','audiorhythmguard','pcmshort','audioindependence') else here)/f'id-{key}-{name}.csv',digest)


def write(key,rows):
    with (here/f'id-audioguardroster-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


meta = {r['clip']:r for r in read(inputs/'id-audioindependence-components.csv',
            '9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')}
day,name,block = ({i:r[k] for i,r in meta.items()} for k in ('day','label','component'))
data = study('audioguardreject','trials','117cbaaf18845fcb1ee314a1d07256716f9105911566f2fea5d9d6a8a50cba44')
slots = study('audiopeakcut','slots','2db73a304050460a87541c3831e0a58067de09961b409705ac3b7e946ece22f3')
absent = study('audioabsent','comparisons','364a5be522e3604c03deed855a5b71ed32ae0c0e372899bd196788ebff5701f7')
clean = {r['clip'] for r in study('audioscreen','clips','ceda78799c10096e0b46d2cd72505e86df4b8a5ae3fc52bf4485824325e4a427')
         if int(r['keep'])}
dc = dict(enumerate(read(inputs/'S01/DominicaCodas.csv',
            '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'),2))
marks = defaultdict(list)
for r in read(here/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69'):
    marks[r['clip']].append(int(r['local']))
events = read(here/'id-sharedmarks-pairs.csv','0a68a7b31dab402235d0b0d24d20f67f9a173a99c669cc308476427b3e85eeb4')
cross = {e[k] for e in events if e['different']=='1' and (e['exact']=='1' or e['partial']=='1')
         for k in ('clip1','clip2')}
unmixed = {i for i in meta if meta[i]['mixed']=='0'}-cross
dur,bank = {},set()
for i,r in meta.items():
    s = dc[int(r['line'])]
    dur[i] = Decimal(s['Duration'])
    t = marks[i]
    if i in clean and s['CodaType']=='1+1+3' and s['nClicks']=='5' and len(t)==5 and min(b-a for a,b in zip(t,t[1:]))>=486:
        bank.add(i)


def key(q,pair):
    a,b = pair.split()
    assert day[a]==day[b]<day[q] and name[a]!=name[b]
    return q,day[a],tuple(sorted((name[a],name[b])))


assert len(set(zip(day.values(),block.values())))==len(set(block.values()))
lookup = {}
for r in slots:
    k = (r['panel'],r['day'],tuple(sorted(r['pair'].split())))
    val = (r['peak_cut'],r['history'],r['trials'])
    assert lookup.setdefault(k,val)==val
    assert bool(r['peak_cut'])==bool(int(r['available']))
    assert all(v<r['day'] for v in r['history'].split())
    assert (len(r['history'].split())>=2)==bool(r['peak_cut'])

audit,ready = [],[]
for panel in ('duration','unmixed'):
    frozen = [r for r in data if r['panel']==panel and r['arm']=='both']
    paired = {(r[k],r['pair']) for r in absent if r['panel']==panel for k in ('query','outsider')}
    assert paired=={(r['clip'],r['pair']) for r in slots if r['panel']==panel}
    assert {(r['clip'],r['pair']) for r in frozen}=={(r['clip'],r['pair']) for r in slots if r['panel']==panel and int(r['available'])}
    queries = {q for q,p in paired}
    pool = bank if panel=='duration' else bank&unmixed
    assert queries<=pool
    universe = set()
    for a,b in combinations(sorted(pool),2):
        if day[a]!=day[b] or name[a]==name[b]:
            continue
        for q in queries:
            ds = [dur[i] for i in (q,a,b)]
            if day[a]<day[q] and len({block[i] for i in (q,a,b)})==3 and max(ds)<=Decimal('1.10')*min(ds):
                universe.add((q,a+' '+b))
    assert paired<=universe
    statuses = defaultdict(list)
    for q,p in sorted(universe):
        k = panel,day[q],tuple(sorted(p.split()))
        source = 'paired' if (q,p) in paired else 'added'
        status = 'missing' if k not in lookup else 'calibrated' if lookup[k][0] else 'unavailable'
        if status=='calibrated':
            ready.append(dict(panel=panel,clip=q,pair=p,peak_cut=lookup[k][0],source=source))
        statuses[source,status,day[q],int(name[q] in key(q,p)[2])].append((q,p))
    for (source,status,d,member),items in sorted(statuses.items()):
        audit.append(dict(panel=panel,source=source,status=status,day=d,member=member,slots=len(items),
                     clips=len({q for q,p in items}),pairs=len({p for q,p in items})))
write('support',audit)

# Frozen search and historical bounds from audioguardreject 1f580e614.
import numpy as np
from scipy.signal import butter,sosfiltfilt,find_peaks
sys.path.insert(0,str(here/'s07-join-audit'))
from common import read_pcm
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


frozen = {r['clip']:r for r in study('audiorhythmguard','clips',
          'b9d20ec951739b53e89ca8151c95980d4e40aed8e8ab13a474cc4b5a73ac7694') if r['method']=='intervals'}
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


available = ready
clips = sorted({i for r in available for i in ids(r)},key=int)
values = {}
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


def offer(q,a,b,method,cut):
    x,y,z = [values[i,method] for i in (q,a,b)]
    if any(isinstance(v,str) for v in (x,y,z)):
        return None
    l,r = abs(x-y),abs(x-z)
    return '' if l==r or -min(l,r)<float(cut) else (a if l<r else b)


prev = {(r['panel'],r['clip'],r['pair']):r for r in data if r['arm']=='both'}
assert len(prev)==sum(r['source']=='paired' for r in ready)
for r in ready:
    q,a,b = ids(r)
    for k in ('height','guard'):
        r[k] = offer(q,a,b,k,r['peak_cut'])
    r['common'] = r['guard'] is not None and r['height'] is not None
    r['agreement'] = r['guard'] if r['guard']==r['height'] else ''
    if r['source']=='paired':
        check = prev[r['panel'],q,r['pair']]
        assert int(check['common'])==r['common']
        for k in ('height','guard'):
            assert name.get(r[k],'')==check[k+'_offer']


def result(q,labels,v):
    if name[q] in labels:
        return ('hit' if v==name[q] else 'wrong') if v else 'hold_member'
    return 'false' if v else 'hold_outsider'


summary,changes,additions = [],[],[]
for panel in ('duration','unmixed'):
    for support in ('all','common'):
        for method in ('height','guard','agreement'):
            baseline = {}
            for scope in ('paired','added','union'):
                pool = [r for r in ready if r['panel']==panel and (r['common'] or support=='all')
                        and (scope=='union' or r['source']==scope)]
                base = dict(panel=panel,support=support,method=method,scope=scope)
                groups = defaultdict(list)
                details = []
                for r in pool:
                    q,d,labels = k = key(r['clip'],r['pair'])
                    w = r[method]
                    groups[k].append(w)
                    details.append((q,result(q,labels,name.get(w,''))))
                votes = []
                for k,offers in groups.items():
                    q,d,labels = k
                    names = {name[w] for w in offers if w}
                    n = len({block[w] for w in offers if w})
                    v = next(iter(names)) if len(names)==1 and n>=2 else ''
                    outcome = result(q,labels,v)
                    votes.append((q,outcome))
                    if scope=='paired':
                        baseline[k] = v
                    elif scope=='added':
                        additions.append(dict(base,clip=q,date=day[q],earlier=d,pair=' '.join(labels),
                          slots=len(offers),searchable=sum(w is not None for w in offers) if method!='agreement' else '',
                          issues=sum(bool(w) for w in offers),components=n,confirmed=v,outcome=outcome))
                    elif k not in baseline or baseline[k]!=v:
                        changes.append(dict(base,clip=q,day=day[q],earlier=d,pair=' '.join(labels),
                                            previous=baseline.get(k,'absent'),now=v,outcome=outcome))
                for level,items in [('slot',details),('component',votes)]:
                    for date in ['all',*sorted({day[q] for q,y in items})]:
                        batch = [(q,y) for q,y in items if date=='all' or day[q]==date]
                        rec = dict(base,level=level,date=date,total=len(batch),clips=len({q for q,y in batch}))
                        for status in ('hit','wrong','false','hold_member','hold_outsider'):
                            qs = [q for q,y in batch if y==status]
                            rec[status],rec[status+'_clips'] = len(qs),len(set(qs))
                        if level=='component' and scope=='union':
                            rec['new_groups'] = sum(k not in baseline for k in groups if date=='all' or day[k[0]]==date)
                            rec['changed'] = sum(r['previous']!='absent' and all(r[k]==v for k,v in base.items())
                                                 and (date=='all' or date==r['day']) for r in changes)
                        summary.append(dict(dict(new_groups='',changed=''),**rec))
write('summary',summary)
write('additions',additions)
if changes:
    write('changes',changes)

# Independent check of every retained cutoff without reading the test name.
from statistics import median
peak = {r['clip']:int(float(r['x39'])) for r in read(here/'id-pooledlag-features.csv',
        '3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')}
calibration = defaultdict(list)
for r in study('audiolink','triples','0577b6c6125720a7870f119520cc6578798a120e04d190298ebc6c2a0d6008fd'):
    i,j,k = r['query'],r['same'],r['rival']
    if not {i,j,k}<=clean:
        continue
    score = -min(abs(peak[i]-peak[u]) for u in (j,k))
    event = day[i],{block[u] for u in (i,j,k)},score
    calibration['duration'].append(event)
    if r['mixed']=='0':
        calibration['unmixed'].append(event)
for (panel,d,(a,b)),(cut,dates,n) in lookup.items():
    byday = defaultdict(list)
    for t,parts,x in calibration[panel]:
        if t<d and parts.isdisjoint([block[a],block[b]]):
            byday[t].append(x)
    assert sorted(byday)==dates.split() and sum(map(len,byday.values()))==int(n)
    if cut:
        assert median(map(median,byday.values()))==float(cut)
