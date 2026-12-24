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
    with (here/f'id-audioguardreject-{key}.csv').open('w',newline='') as f:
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


work = Path(sys.argv[1])


def study(key,name,digest):
    return read((work if key=='audiorhythmguard' else here)/f'id-{key}-{name}.csv',digest)


slots = study('audiopeakcut','slots','2db73a304050460a87541c3831e0a58067de09961b409705ac3b7e946ece22f3')
old = {(r['panel'],r['arm'],r['pair'],r['clip']):r for r in study('audioblindcut','trials',
       'e867017d635f863bc7f8e69a65b01e3d0704e37bb2e3bf87a67469bb5747f895') if r['metric']=='peak'}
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
    inventory.append(dict(clip=i,day=d,history=len(prior),feasible=feasible,status=reason))
write('inventory',inventory)


def decision(r,arm,method):
    q,a,b = ids(r)
    query = method if arm in ('both','query') else 'marked'
    gallery = method if arm in ('both','reference') else 'marked'
    v = [values[q,query],values[a,gallery],values[b,gallery]]
    for cause in ('no_history','infeasible','cut'):
        if any(isinstance(x,str) and x==cause for x in v):
            return 'member_hold' if r['role']=='query' else 'outsider_hold',cause,''
    left,right = abs(v[0]-v[1]),abs(v[0]-v[2])
    winner = '' if left==right else meta[a if left<right else b]['label']
    score = -min(left,right)
    reason = 'tie' if not winner else 'below' if score<float(r['peak_cut']) else 'issued'
    if r['role']=='outsider':
        result = 'false_accept' if reason=='issued' else 'outsider_hold'
    else:
        result = ('hit' if winner==r['label'] else 'wrong') if reason=='issued' else 'member_hold'
    if method!='guard':
        check = old[r['panel'],arm if method=='height' else 'marked',r['pair'],q]
        assert float(check['score'])==score and check['winner']==winner and check['reason']==reason
        assert check['outcome']==result and check['cut']==r['peak_cut']
    return result,reason,winner if reason=='issued' else ''


summary,details = [],[]
for panel in ('duration','unmixed'):
    pool = [r for r in slots if r['panel']==panel]
    for arm in ('query','reference','both'):
        group = []
        for r in pool:
            if not int(r['available']):
                continue
            row = {k:r[k] for k in ('panel','day','earlier','clip','pair','role','label')}
            row['arm'] = arm
            for method in ('marked','height','guard'):
                row[method],row[method+'_reason'],row[method+'_offer'] = decision(r,arm,method)
            row['common'] = int(all(row[k+'_reason'] in ('tie','below','issued') for k in ('height','guard')))
            group.append(row)
        details.extend(group)
        cuts = [('all',''),('drop_label','5560')]+[(k,v) for k in ('day','earlier','clip')
                                                 for v in sorted({r[k] for r in group})]
        for field,v in cuts:
            def valid(r):
                return not v or r.get(field)==v or (field=='drop_label' and all(meta[i]['label']!=v for i in ids(r)))
            for support in ('all','common'):
                g = [r for r in group if valid(r) and (support=='all' or r['common'])]
                item = dict(panel=panel,arm=arm,cut=field,value=v,support=support,slots=len(g),
                            clips=len({r['clip'] for r in g}),unavailable=sum(valid(r) and not int(r['available']) for r in pool))
                for reason in ('no_history','infeasible','cut','tie','below'):
                    item['reason_'+reason] = sum(r['guard_reason']==reason for r in g)
                for k in ('hit','wrong','member_hold','false_accept','outsider_hold'):
                    for method in ('height','guard'):
                        chosen = [r for r in g if r[method]==k]
                        item[method+'_'+k] = len(chosen)
                        item[method+'_'+k+'_clips'] = len({r['clip'] for r in chosen})
                    item[k+'_lost'] = sum(r['height']==k and r['guard']!=k for r in g)
                    item[k+'_added'] = sum(r['height']!=k and r['guard']==k for r in g)
                summary.append(item)
write('trials',details)
write('summary',summary)
