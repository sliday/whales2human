"""Transfer fixed marked thresholds to blind selections."""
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
    with (here/f'id-audioguardfineblind-{key}.csv').open('w',newline='') as f:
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

    k = int(curve.argmax())
    shift = 0.
    if 0<k<len(curve)-1:
        l,c,r = curve[k-1:k+2]
        if l-2*c+r<0:
            shift = float(np.clip(.5*(l-r)/(l-2*c+r),-.5,.5))
    return dict(native=k+89,fine=k+89+shift)




def study(key,name,digest):
    return read((Path(sys.argv[1]) if key in ('audioscreen','audiolink','audiorhythmguard','audiorhythmtransfer','markambiguity','pcmshort','audioindependence') else here)/f'id-{key}-{name}.csv',digest)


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
inventory = []
for i in clips:
    d = meta[i]['day']
    line = int(meta[i]['line'])
    assert line not in bad and days[line]==d and line in history
    pool = [j for j in history if days[j]<d]
    prior = [j for j in pool if j not in bad]
    assert limits(pool)==limits(prior)
    x = read_pcm(str(paths[i]))[0][:,0].astype(float)
    picks = detect(x)
    assert len(picks)==15
    ts = ()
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
    for m,times in [('height',sorted(picks[:5])),('guard',ts)]:
        result = measure(x,times)
        values[i,m] = result
        if result:
            result['bytes'] = b''.join(x[t-88:t+353].astype('<i2').tobytes() for t in times)
        inventory.append(dict(clip=i,day=d,method=m,native=result['native'] if result else '',
                              fine=result['fine'] if result else '',samples=' '.join(map(str,times))))
write('inventory',inventory)

from fractions import Fraction as F
prior = {(r['panel'],r['clip'],r['pair'],r['method']):float(r['limit']) for r in study('audioguardfine','slots',
         '6c465a7565ed9be9d932e011b7690d4cebec4b272c9c2f7aeb7a3ace46ba106b')}
old = {(r['panel'],r['clip'],r['pair']):r for r in study('audioguardreject','trials',
       '117cbaaf18845fcb1ee314a1d07256716f9105911566f2fea5d9d6a8a50cba44') if r['arm']=='both'}
rows,summary,copies = [],[],[]
for panel in ('duration','unmixed'):
    for support in ('common','all'):
        sample = [r for r in available if r['panel']==panel and (support=='all' or int(old[panel,r['clip'],r['pair']]['common']))]
        for method in ('height','guard'):
            groups = defaultdict(list)
            for r in sample:
                q,a,b = ids(r)
                prev = old[panel,q,r['pair']]
                assert int(prev['common'])==int(all(values[i,m] for i in ids(r) for m in ('height','guard')))
                groups[r['day'],r['pair']].append(r)
            details = []
            for (day,pair),g in groups.items():
                duplicates = defaultdict(list)
                for r in g:
                    q = r['clip']
                    if all(values[i,method] for i in ids(r)):
                        duplicates[values[q,method]['bytes']].append(q)
                linked = set()
                for batch in duplicates.values():
                    if len(batch)>1:
                        linked.update(batch)
                        copies.append(dict(panel=panel,support=support,search=method,day=day,pair=pair,
                                           clips=' '.join(batch),names=' '.join(meta[t]['label'] for t in batch)))
                batch = defaultdict(list)
                for r in g:
                    q,a,b = ids(r)
                    ok = all(values[i,method] for i in ids(r))
                    for metric in ('native','fine'):
                        limit = prior[panel,q,pair,metric]
                        distance,winner = None,''
                        if ok:
                            x,y,z = [values[i,method][metric] for i in ids(r)]
                            u,v = abs(x-y),abs(x-z)
                            distance = min(u,v)
                            if u!=v:
                                winner = meta[a if u<v else b]['label']
                        issue = int(bool(winner) and distance<=limit)
                        if metric=='native':
                            assert (winner if issue else '')==old[panel,q,pair][method+'_offer']
                        status = 'hit' if winner==r['label'] else 'wrong' if r['role']=='query' else 'false'
                        batch[metric].append(dict(panel=panel,support=support,search=method,metric=metric,
                              clip=q,day=day,pair=pair,valid=int(ok),duplicate=int(q in linked),distance=distance,
                              limit=limit,winner=winner,status=status if winner else 'hold',issue=issue))
                quota = min(sum(r['issue'] for r in batch['native']),
                            *(sum(bool(r['winner']) for r in sub) for sub in batch.values()))
                for sub in batch.values():
                    scores = sorted(r['distance'] for r in sub if r['winner'])
                    bound = scores[quota-1] if quota else -1
                    w = F(quota-scores.index(bound),scores.count(bound)) if quota else F(0)
                    for r in sub:
                        r['offline'] = (w if r['distance']==bound else F(int(r['distance']<bound))) if r['winner'] else F(0)
                    assert sum(r['offline'] for r in sub)==quota
                    details.extend(sub)
            rows.extend(details)
            for metric in ('native','fine'):
                chosen = [r for r in details if r['metric']==metric]
                cuts = [('all','all')]+[(k,v) for k in ('day','clip') for v in sorted({r[k] for r in chosen})]
                for field,v in cuts:
                    group = [r for r in chosen if field=='all' or r[field]==v]
                    for mode in ('issue','offline'):
                        rec = dict(panel=panel,support=support,search=method,metric=metric,mode=mode,split=field,
                                   value=v,n=len(group),unavailable=sum(1-r['valid'] for r in group),
                                   duplicate=sum(r['duplicate'] for r in group),
                                   issues=sum(r[mode] for r in group),
                                   hold=len(group)-sum(r[mode] for r in group))
                        for status in ('hit','wrong','false'):
                            sel = [r for r in group if r['status']==status and r[mode]]
                            rec[status] = sum(r[mode] for r in sel)
                            rec[status+'_clips'] = len({r['clip'] for r in sel})
                            rec[status+'_dup'] = sum(r[mode]*r['duplicate'] for r in sel)
                        summary.append(rec)
write('slots',rows)
write('duplicates',copies)
write('summary',summary)
