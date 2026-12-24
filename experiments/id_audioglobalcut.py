"""Historical two-reference calibration without evaluation PCM components."""
from collections import defaultdict, Counter
from hashlib import sha256
from pathlib import Path
from statistics import median
import csv
import sys
import numpy as np

here = Path(__file__).resolve().parent


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-audioglobalcut-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


prior = Path(sys.argv[1])
slots = read(prior/'id-audiocalibrate-availability.csv','8bd76ade512612893f53b28035a0a9ad213775f2835e6ecf86fdfae22c1f2151')
old = read(prior/'id-audiocalibrate-decisions.csv','1d2463729586da550dc96532e1b22d1e864d18c130d5c848a30d8a568f2f0fe3')
source = read(Path(sys.argv[2]),'0577b6c6125720a7870f119520cc6578798a120e04d190298ebc6c2a0d6008fd')
screen = read(Path(sys.argv[3]),'ceda78799c10096e0b46d2cd72505e86df4b8a5ae3fc52bf4485824325e4a427')
meta = {r['clip']:r for r in read(Path(sys.argv[4]),'9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')}
events = read(here/'id-sharedmarks-pairs.csv','0a68a7b31dab402235d0b0d24d20f67f9a173a99c669cc308476427b3e85eeb4')
clean = {r['clip'] for r in screen if r['keep']=='1'}
cross = {e[k] for e in events if e['different']=='1' and (e['exact']=='1' or e['partial']=='1')
         for k in ('clip1','clip2')}
unmixed = {i for i in meta if meta[i]['mixed']=='0'}-cross
day,name,block = ({i:r[k] for i,r in meta.items()} for k in ('day','label','component'))
assert len(set(zip(block.values(),day.values())))==len(set(block.values()))
marks = Counter(r['clip'] for r in read(here/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69'))
features = read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')
profile = {}
for r in features:
    v = np.array([float(r[f'x{j}']) for j in range(9,39)])
    profile[r['clip']] = v/np.linalg.norm(v)


def score(a,b,q):
    x,y = profile[a]@profile[q],profile[b]@profile[q]
    return (float(max(x,y)),float(abs(x-y)),'' if abs(x-y)<=1e-12 else name[a if x>y else b])


hist = defaultdict(list)
for r in source:
    a,b = sorted((r['same'],r['rival']))
    q = r['query']
    ids = {a,b,q}
    if not ids<=clean:
        continue
    assert day[a]==day[b]<day[q] and name[a]!=name[b] and name[q] in (name[a],name[b])
    assert len({block[i] for i in ids})==3 and r['kind']=='1+1+3' and len({marks[i] for i in ids})==1
    trial = (day[q],(a,b),ids,{block[i] for i in ids},{name[a],name[b]},score(a,b,q))
    hist['duration',marks[q]].append(trial)
    if ids<=unmixed:
        hist['unmixed',marks[q]].append(trial)

modes = ('reuse','no_clip','primary','collapse','roster','all_names')
cache = {}
def calibrate(panel,a,b,d,mode,extra=''):
    # No historical trial can share the evaluation query component, by date.
    key = panel,a,b,d,mode,extra
    if key in cache:
        return cache[key]
    refs,blocks = {a,b},{block[a],block[b]}
    excluded = {name[a],name[b],extra}
    dates = defaultdict(lambda:defaultdict(list))
    repeated = count = 0
    for date,pair,ids,parts,names,scores in hist[panel,marks[a]]:
        if date>=d or pair==(a,b):
            continue
        if mode=='no_clip' and ids&refs:
            continue
        if mode not in ('reuse','no_clip') and parts&blocks:
            continue
        if mode in ('roster','all_names') and names&excluded:
            continue
        dates[date][pair].append(scores)
        count += 1
        repeated += bool(parts&blocks)
    def daily(groups,j):
        if mode=='collapse':
            return median(median(v[j] for v in group) for group in groups.values())
        return median(v[j] for group in groups.values() for v in group)
    cut = ['','']
    if mode!='all_names' and len(dates)>=2:
        cut = [median(daily(groups,j) for groups in dates.values()) for j in range(2)]
    result = dict(days=len(dates),dates=' '.join(sorted(dates)),trials=count,
                  pairs=sum(map(len,dates.values())),reused=repeated,maximum_cut=cut[0],gap_cut=cut[1])
    cache[key] = result
    return result


prior_scores = {(r['panel'],r['pair'],r['clip']):r for r in old}
rows = []
for r in slots:
    panel,d,q = r['panel'],r['day'],r['clip']
    a,b = r['pair'].split()
    assert day[a]==day[b]<d==day[q] and marks[a]==marks[b]==marks[q]
    s,g,w = score(a,b,q)
    ref = prior_scores.get((panel,r['pair'],q))
    if ref:
        assert abs(s-float(ref['maximum']))<1e-12 and abs(g-float(ref['gap']))<1e-12 and w==ref['winner']
    for mode in modes:
        cal = calibrate(panel,a,b,d,mode,name[q] if mode=='all_names' else '')
        out = dict(panel=panel,day=d,pair=r['pair'],clip=q,role=r['role'],mode=mode,**cal)
        for k,v in [('forced',None),('maximum',s),('gap',g)]:
            if cal['days']<2 or mode=='all_names':
                status = ''
            else:
                accept = bool(w) and (k=='forced' or v>=cal[k+'_cut'])
                if r['role']=='outsider':
                    status = 'false_accept' if accept else 'outsider_hold'
                else:
                    status = ('hit' if w==name[q] else 'wrong') if accept else 'member_hold'
            out[k] = status
        rows.append(out)
write('slots',rows)
print({k:len(v) for k,v in hist.items()})

summary,contrasts = [],[]
outcomes = ('hit','wrong','member_hold','false_accept','outsider_hold')
for panel in ('duration','unmixed'):
    dates = sorted({r['day'] for r in slots if r['panel']==panel})
    available = {}
    for mode in modes:
        pool = [r for r in rows if r['panel']==panel and r['mode']==mode]
        available[mode] = {(r['pair'],r['clip']):r for r in pool if r['days']>=2}
        for cut,value in [('all','')]+[(c,d) for c in ('day','omit') for d in dates]:
            sub = [r for r in pool if cut=='all' or (r['day']==value)==(cut=='day')]
            ready = [r for r in sub if r['days']>=2]
            for rule in (('coverage',) if mode=='all_names' else ('forced','maximum','gap')):
                rec = dict(panel=panel,mode=mode,cut=cut,value=value,rule=rule,slots=len(sub),
                           unavailable=len(sub)-len(ready),eligible=len(ready),
                           days=len({r['day'] for r in ready}),pairs=len({r['pair'] for r in ready}),
                           clips=len({r['clip'] for r in ready}),components=len({block[r['clip']] for r in ready}),
                           members=sum(r['role']=='query' for r in ready),outsiders=sum(r['role']=='outsider' for r in ready),
                           overlap_slots=sum(r['reused']>0 for r in ready))
                for outcome in outcomes:
                    rec[outcome] = sum(r[rule]==outcome for r in ready) if rule!='coverage' else ''
                summary.append(rec)
    available['identical'] = {(r['pair'],r['clip']):dict(maximum=r['maximum_status'],gap=r['gap_status'])
                               for r in old if r['panel']==panel}
    for mode in ('reuse','no_clip','collapse','roster','identical'):
        primary,other = available['primary'],available[mode]
        shared = sorted(primary.keys() & other.keys())
        for rule in ('maximum','gap'):
            rec = dict(panel=panel,vs=mode,rule=rule,common=len(shared),only_primary=len(primary)-len(shared),
                       only_other=len(other)-len(shared),changed=sum(primary[i][rule]!=other[i][rule] for i in shared))
            for which,pool in [('primary',primary),('other',other)]:
                for outcome in outcomes:
                    rec[which+'_'+outcome] = sum(pool[i][rule]==outcome for i in shared)
            contrasts.append(rec)
write('summary',summary)
write('contrasts',contrasts)
