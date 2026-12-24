"""Within-date PCM equality before applying frozen catalogue decisions."""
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
    with (here/f'id-audioguardduplicate-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


from itertools import combinations
from decimal import Decimal as D, ROUND_CEILING, ROUND_FLOOR
from datetime import datetime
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




def study(key,name,digest):
    return read((Path(sys.argv[1]) if key in ('audioscreen','audiolink','audiorhythmguard','pcmshort','audioindependence') else here)/f'id-{key}-{name}.csv',digest)


slots = study('audiopeakcut','slots','2db73a304050460a87541c3831e0a58067de09961b409705ac3b7e946ece22f3')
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


from collections import Counter
queries = {r['clip'] for r in slots}
day = {i:r['day'] for i,r in meta.items()}
dates = {day[i] for i in queries}
wide = {i for i in day if day[i] in dates and int(meta[i]['line']) in history.keys()-bad}
assert queries<=wide
batches = {'queries':queries,'wide':wide}
audio,windows,inventory = {},{},[]
examples = {}
for i in sorted(wide):
    d = day[i]
    pcm,rate = read_pcm(str(paths[i]))
    assert rate==44100 and pcm.shape[1]==1
    audio[i] = pcm[:,0]
    x = audio[i].astype(float)
    picks = detect(x)
    assert len(picks)==15
    prior = [j for j in history if j not in bad and days[j]<d]
    valid = []
    if prior:
        lo,hi = limits(prior)
        rank = {t:j+1 for j,t in enumerate(picks)}
        for seq in combinations(sorted(picks),5):
            timing = [seq[-1]-seq[0],*np.diff(seq)]
            if all(a<=v<=b for a,v,b in zip(lo,timing,hi)):
                valid.append((sum(rank[t] for t in seq),seq))
    for method,ts in [('height',sorted(picks[:5])),('guard',min(valid)[1] if valid else ())]:
        counts = Counter()
        for t in ts:
            if t<88 or t+353>len(x):
                continue
            cut = audio[i][t-88:t+353]
            if not np.ptp(cut):
                continue
            digest = sha256(cut.astype('<i2').tobytes()).digest()
            assert np.array_equal(examples.setdefault(digest,cut),cut)
            counts[digest]+=1
        windows[i,method] = counts
        assert (sum(counts.values())==5)==(measure(x,ts) is not None)
        inventory.append(dict(clip=i,day=d,query=int(i in queries),method=method,
                              windows=sum(counts.values()),distinct=len(counts),samples=' '.join(map(str,ts))))
write('inventory',inventory)
shared = defaultdict(int)
for r in study('pcmshort','all','c57f4055af1861fb04c3308a0aadb5bbc8d380bf89313ad462a2611cc0575940'):
    a,b = r['a'],r['b']
    if a not in wide or b not in wide or day[a]!=day[b]:
        continue
    u,v,n = [int(r[k]) for k in ('start_a','start_b','frames')]
    assert n>=64 and r['reverse']=='0' and np.ptp(audio[a][u:u+n])
    assert np.array_equal(audio[a][u:u+n],audio[b][v:v+n])
    shared[tuple(sorted((a,b)))]+=n

flags = defaultdict(set)
pairs = []
for batch,ids in batches.items():
    for a,b in combinations(sorted(ids),2):
        if day[a]!=day[b]:
            continue
        n = shared[a,b]
        hits = {m:sum((windows[a,m]&windows[b,m]).values()) for m in ('height','guard')}
        assert n or not any(hits.values())
        if not n:
            continue
        pairs.append(dict(batch=batch,day=day[a],a=a,b=b,frames=n,**hits))
        for method,k in hits.items():
            for policy,apply in [('file',True),('one',k>=1),('five',k==5)]:
                if apply:
                    for m in (method,'agreement'):
                        flags[batch,m,policy].update((a,b))

# Only now classify the frozen pairs and score the withheld offers.
name = {i:r['label'] for i,r in meta.items()}
for r in pairs:
    r['conflict'] = int(name[r['a']]!=name[r['b']])
write('pairs',pairs)
audit = []
for batch,ids in batches.items():
    for d in ['all',*sorted(dates)]:
        members = {i for i in ids if d in ('all',day[i])}
        for m in ('height','guard','agreement'):
            for policy in ('file','one','five'):
                def matches(r):
                    k = max(r['height'],r['guard']) if m=='agreement' else r[m]
                    return policy=='file' or k>=(5 if policy=='five' else 1)
                sub = [r for r in pairs if r['batch']==batch and r['a'] in members and matches(r)]
                blocked = members & flags[batch,m,policy]
                assert blocked=={r[k] for r in sub for k in ('a','b')}
                audit.append(dict(batch=batch,day=d,method=m,policy=policy,clips=len(members),
                                  pairs=len(sub),conflicts=sum(r['conflict'] for r in sub),
                                  veto=len(blocked),veto_queries=len(blocked&queries)))
write('audit',audit)

data = study('audioguardreject','trials','117cbaaf18845fcb1ee314a1d07256716f9105911566f2fea5d9d6a8a50cba44')
votes = study('audioguardvotes','decisions','b87a2018a660cb820957f894b2c3f1a8540413bc85da9f5ac8e0bdbe3333647f')
frozen = defaultdict(list)
for r in data:
    if r['arm']!='both':
        continue
    assert name[r['clip']]==r['label']
    for support in ['all']+(['common'] if int(r['common']) else []):
        for m in ('height','guard','agreement'):
            w = r[m+'_offer'] if m!='agreement' else (r['height_offer'] if r['height_offer']==r['guard_offer'] else '')
            frozen[r['panel'],support,m,'slot'].append((r['clip'],r['role']=='query',w))
for r in votes:
    frozen[r['panel'],r['support'],r['method'],r['rule']].append((r['clip'],bool(int(r['member'])),r['offer']))
summary = []
for (panel,support,m,rule),items in frozen.items():
    for batch in batches:
        for d in ['all',*sorted({day[q] for q,_,_ in items})]:
            group = [(q,member,w) for q,member,w in items if d in ('all',day[q])]
            for policy in ('none','five','one','file'):
                veto = flags[batch,m,policy]
                counts = Counter()
                for q,member,w in group:
                    if q in veto:
                        if w:
                            counts['lost_hit' if w==name[q] else 'lost_error']+=1
                        w = ''
                    outcome = ('hit' if w==name[q] else 'wrong' if member else 'false') if w else (
                              'hold_member' if member else 'hold_outsider')
                    counts[outcome]+=1
                ids = {q for q,_,_ in group}
                summary.append(dict(batch=batch,panel=panel,support=support,method=m,rule=rule,day=d,
                                   policy=policy,n=len(group),clips=len(ids),vetoed=len(ids&veto),
                                   **{k:counts[k] for k in ('hit','wrong','false','hold_member','hold_outsider','lost_hit','lost_error')}))
write('summary',summary)

# Compare all three vetoes on the actual decision support, including votes.
for j in range(0,len(summary),4):
    untouched,five,one,file_run = summary[j:j+4]
    assert all(five[k]==one[k]==file_run[k] for k in five if k!='policy')
    assert all(untouched[k]==five[k] for k in ('n','clips'))
    assert untouched['hit']==five['hit']+five['lost_hit']
    assert untouched['wrong']+untouched['false']==five['wrong']+five['false']+five['lost_error']
for panel,support,m,rule in frozen:
    if rule=='slot':
        qs = {q for q,_,_ in frozen[panel,support,m,rule]}
        for batch in batches:
            assert len({frozenset(qs&flags[batch,m,p]) for p in ('five','one','file')})==1
