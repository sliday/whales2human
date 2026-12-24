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
    with (here/f'id-audioguardconsensus-{key}.csv').open('w',newline='') as f:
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
from scipy.optimize import milp,Bounds,LinearConstraint
from fractions import Fraction as F

frozen_rows = study('audioguardreject','trials','117cbaaf18845fcb1ee314a1d07256716f9105911566f2fea5d9d6a8a50cba44')
index = {(r['panel'],r['clip'],r['pair']):r for r in available}
data = [r for r in frozen_rows if r['arm']=='both']
assert len(data)==len(index)
for r in data:
    src = index[r['panel'],r['clip'],r['pair']]
    for method in ('height','guard'):
        lags3 = [values[i,method] for i in ids(r)]
        if any(isinstance(v,str) for v in lags3):
            assert not r[method+'_offer'] and r[method+'_reason'] in lags3
            continue
        q,a,b = lags3
        left,right = abs(q-a),abs(q-b)
        issue = left!=right and -min(left,right)>=float(src['peak_cut'])
        r[method+'_gap'] = abs(left-right)
        chosen = r['pair'].split()[int(right<left)]
        assert r[method+'_offer']==(meta[chosen]['label'] if issue else '')
    r['joint'] = bool(r['height_offer']) and r['height_offer']==r['guard_offer']
    r['disagree'] = bool(r['height_offer'] and r['guard_offer']) and not r['joint']
    r['blocks'] = tuple(meta[i]['component'] for i in ids(r))
    assert len(set(r['blocks']))==3


def capacity(g,refs_only):
    cells = sorted({tuple(sorted(r['blocks'][int(refs_only):])) for r in g})
    if not cells:
        return 0
    mat = np.array([[int(k in t) for t in cells] for k in sorted(set().union(*cells))])
    fit = milp(-np.ones(len(cells)),bounds=Bounds(0,1),integrality=1,
               constraints=LinearConstraint(mat,0,1),options={'mip_rel_gap':0})
    assert fit.success and fit.mip_gap<1e-10 and np.all(mat@np.rint(fit.x)<=1)
    return int(round(-fit.fun))


def policies(g):
    k = sum(r['joint'] for r in g)
    yield 'agreement','height',[int(r['joint']) for r in g],0
    for m in ('height','guard'):
        gaps = [r[m+'_gap'] if r[m+'_offer'] else -1 for r in g]
        issued = [s for s in gaps if s>=0]
        n = len(issued)
        assert k<=n
        yield m,m,[int(s>=0) for s in gaps],0
        yield m+'_random',m,[F(k,n) if s>=0 else 0 for s in gaps],0
        if not k:
            yield m+'_gap',m,[0]*len(g),0
            continue
        boundary = sorted(issued,reverse=True)[k-1]
        ntie = issued.count(boundary)
        part = F(k-sum(v>boundary for v in issued),ntie)
        weights = [part if s==boundary else int(s>boundary) for s in gaps]
        assert sum(weights)==k
        yield m+'_gap',m,weights,ntie


summary,errors = [],[]
for panel in ('duration','unmixed'):
    pool = [r for r in data if r['panel']==panel]
    for support in ('common','all'):
        rows = [r for r in pool if support=='all' or int(r['common'])]
        dates = sorted({r['day'] for r in pool})
        clips = sorted({r['clip'] for r in rows},key=int)
        for omit in ['']+clips:
            evaluate = [r for r in rows if r['clip']!=omit]
            groups = [('drop_clip' if omit else 'all',omit,evaluate)]
            if not omit:
                groups.extend(('day',d,[r for r in evaluate if r['day']==d]) for d in dates)
                groups.extend(('clip',i,[r for r in evaluate if r['clip']==i]) for i in clips)
            ledger = defaultdict(list)
            for d in dates:
                g = [r for r in evaluate if r['day']==d]
                for policy,m,w,ties in policies(g):
                    ledger[policy].append((m,{(r['clip'],r['pair']):v for r,v in zip(g,w)},ties,d))
            for cut,v,g in groups:
                k = sum(r['joint'] for r in g)
                for policy,parts in ledger.items():
                    m = parts[0][0]
                    table = {key:z for _,mapping,_,_ in parts for key,z in mapping.items()}
                    sel = [table[r['clip'],r['pair']] for r in g]
                    if cut!='clip' and policy not in ('height','guard'):
                        assert sum(sel)==k
                    item = dict(panel=panel,support=support,cut=cut,value=v,policy=policy,
                                slots=len(g),queries=len({r['clip'] for r in g}),quota=k,issued=float(sum(sel)),
                                disagreement=sum(r['disagree'] for r in g),
                                boundary_ties=sum(t for _,_,t,d in parts if any(r['day']==d for r in g)))
                    for key in ('hit','wrong','false_accept'):
                        item[key] = float(sum(z for r,z in zip(g,sel) if r[m]==key))
                    item['member_hold'] = sum(r['role']=='query' for r in g)-item['hit']-item['wrong']
                    item['outsider_hold'] = sum(r['role']=='outsider' for r in g)-item['false_accept']
                    summary.append(item)
        if support=='common':
            for method in ('agreement','height','guard'):
                for error in ('wrong','false_accept','either'):
                    g = [r for r in rows if (method!='agreement' or r['joint']) and
                         r['height' if method=='agreement' else method] in (('wrong','false_accept') if error=='either' else (error,))]
                    errors.append(dict(panel=panel,method=method,error=error,n=len(g),
                         queries=len({r['clip'] for r in g}),query_components=len({r['blocks'][0] for r in g}),
                         pairs=len({r['pair'] for r in g}),ref_blocks=len({b for r in g for b in r['blocks'][1:]}),
                         component_pairs=len({tuple(sorted(r['blocks'][1:])) for r in g}),
                         days=len({r['day'] for r in g}),max_refs=capacity(g,True),max_all=capacity(g,False)))
write('summary',summary)
write('errors',errors)

# Independent enumeration for agreement errors. Each step fixes a query
# component at most once and excludes all used reference components.
for panel in ('duration','unmixed'):
    g = [r for r in data if r['panel']==panel and r['joint'] and r['height'] in ('false_accept','wrong')]
    for refs,field in [(True,'max_refs'),(False,'max_all')]:
        sets = {frozenset(r['blocks'][int(refs):]) for r in g}
        possible = {frozenset()}
        for s in sets:
            possible |= {t|s for t in possible if t.isdisjoint(s)}
        target = next(r[field] for r in errors if r['panel']==panel and r['method']=='agreement' and r['error']=='either')
        assert max(map(len,possible))==target*(2 if refs else 3)
