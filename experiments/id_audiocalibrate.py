"""Audit membership calibration history for exact audioabsent reference pairs."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import sys
import numpy as np
from scipy.optimize import milp,Bounds,LinearConstraint

here = Path(__file__).resolve().parent


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-audiocalibrate-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


comparisons = read(Path(sys.argv[1]),'364a5be522e3604c03deed855a5b71ed32ae0c0e372899bd196788ebff5701f7')
source = read(Path(sys.argv[2]),'0577b6c6125720a7870f119520cc6578798a120e04d190298ebc6c2a0d6008fd')
screen = read(Path(sys.argv[3]),'ceda78799c10096e0b46d2cd72505e86df4b8a5ae3fc52bf4485824325e4a427')
meta = {r['clip']:r for r in read(Path(sys.argv[4]),'9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')}
events = read(here/'id-sharedmarks-pairs.csv','0a68a7b31dab402235d0b0d24d20f67f9a173a99c669cc308476427b3e85eeb4')
clean = {r['clip'] for r in screen if r['keep']=='1'}
cross = {e[k] for e in events if e['different']=='1' and (e['exact']=='1' or e['partial']=='1')
         for k in ('clip1','clip2')}
unmixed = {i for i in meta if meta[i]['mixed']=='0'}-cross
day = {i:r['day'] for i,r in meta.items()}
block = {i:r['component'] for i,r in meta.items()}
assert len(set(zip(block.values(),day.values())))==len(set(block.values()))


def capacity(cells):
    if not cells:
        return 0
    matrix = [[int(v in c) for c in cells] for v in sorted(set.union(*cells))]
    fit = milp(-np.ones(len(cells)),bounds=Bounds(0,1),integrality=1,
               constraints=LinearConstraint(matrix,0,1),options={'mip_rel_gap':0})
    assert fit.success and fit.mip_gap<1e-10
    return int(round(-fit.fun))


slots,support,qualified = [],[],[]
for panel,allowed in [('duration',clean),('unmixed',clean&unmixed)]:
    history = defaultdict(set)
    for r in source:
        a,b,q = r['same'],r['rival'],r['query']
        if {a,b,q}<=allowed:
            assert day[a]==day[b]<day[q]
            history[' '.join(sorted([a,b]))].add(q)
    assert sum(map(len,history.values()))==(2656 if panel=='duration' else 109)
    seen = {}
    ready = []
    for r in comparisons:
        if r['panel']!=panel:
            continue
        pair,d = r['pair'],r['day']
        a,b = pair.split()
        assert {a,b,r['query'],r['outsider']}<=allowed
        assert day[a]==day[b]==r['earlier']<d
        assert r['query'] in history[pair] and r['outsider'] not in history[pair]
        cal = sorted(q for q in history[pair] if day[a]<day[q]<d)
        dates = sorted({day[q] for q in cal})
        for field in ('query','outsider'):
            q = r[field]
            assert day[q]==d and (meta[q]['label'] in (meta[a]['label'],meta[b]['label']))==(field=='query')
            item = dict(panel=panel,day=d,pair=pair,clip=q,role=field,days=len(dates),
                        available=int(len(dates)>=2),cal_dates=' '.join(dates),cal_clips=' '.join(cal))
            assert seen.setdefault((pair,q),item)==item
        if len(dates)>=2:
            ready.append(r)
    slots.extend(seen.values())
    for d in ['all']+sorted({r['day'] for r in seen.values()}):
        group = [r for r in seen.values() if d=='all' or d==r['day']]
        cells = []
        for r in ready:
            if d=='all' or d==r['day']:
                used = {block[i] for i in [*r['pair'].split(),r['query'],r['outsider']]}
                assert len(used)==4
                cells.append(used|{r['day']})
        cap = capacity(cells)
        if d=='all' and cap>=2:
            qualified.append(panel)
        available = [r for r in group if r['available']]
        rec = dict(panel=panel,day=d,slots=len(group),pairs=len({r['pair'] for r in group}),
                   zero=sum(r['days']==0 for r in group),one=sum(r['days']==1 for r in group),
                   available=len(available),ready_pairs=len({r['pair'] for r in available}),
                   ready_clips=len({r['clip'] for r in available}),comparisons=len(cells),distinct_days=cap)
        for field in ('query','outsider'):
            for status in (0,1):
                rec[field+('_available' if status else '_unavailable')] = sum(
                    r['role']==field and r['available']==status for r in group)
        support.append(rec)
write('availability',slots)
write('support',support)
print(qualified)

from statistics import median
features = read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')
profile = {}
for r in features:
    v = np.array([float(r[f'x{j}']) for j in range(9,39)])
    profile[r['clip']] = v/np.linalg.norm(v)


def score(pair,i):
    a,b = pair.split()
    x,y = profile[a]@profile[i],profile[b]@profile[i]
    winner = '' if abs(x-y)<=1e-12 else meta[a if x>y else b]['label']
    return dict(maximum=max(x,y),gap=abs(x-y),winner=winner)


results,summary = [],[]
for panel in qualified:
    eligible = [r for r in slots if r['panel']==panel and r['available']]
    for r in eligible:
        pair,q = r['pair'],r['clip']
        forecast = score(pair,q)
        rec = dict(**r,**forecast)
        history = [score(pair,i) for i in r['cal_clips'].split()]
        for key in ('forced','maximum','gap'):
            if key!='forced':
                rec[key+'_cut'] = median(h[key] for h in history)
            accept = bool(forecast['winner']) and (key=='forced' or forecast[key]>=rec[key+'_cut'])
            rec[key+'_decision'] = forecast['winner'] if accept else ''
            if r['role']=='outsider':
                verdict = 'false_accept' if accept else 'outsider_hold'
            elif not accept:
                verdict = 'member_hold'
            else:
                verdict = 'hit' if forecast['winner']==meta[q]['label'] else 'wrong'
            rec[key+'_status'] = verdict
        results.append(rec)
    for r in comparisons:
        if r['panel']==panel:
            x,y = [score(r['pair'],r[k]) for k in ('query','outsider')]
            for metric,stored in [('maximum','profile_difference'),('gap','gap_difference')]:
                assert abs(x[metric]-y[metric]-float(r[stored]))<=1e-12
    dates = sorted({r['day'] for r in eligible})
    for cut,d in [('all','')]+[(k,v) for k in ('day','omit') for v in dates]:
        sub = [r for r in results if r['panel']==panel and (not d or (d==r['day'])==(cut=='day'))]
        for rule in ('forced','maximum','gap'):
            row = dict(panel=panel,cut=cut,value=d,rule=rule,slots=len(sub),
                       clips=len({r['clip'] for r in sub}),components=len({block[r['clip']] for r in sub}))
            for outcome in ('hit','wrong','member_hold','false_accept','outsider_hold'):
                row[outcome] = sum(r[rule+'_status']==outcome for r in sub)
            assert sum(list(row.values())[-5:])==len(sub)
            summary.append(row)
if results:
    write('decisions',results)
    write('summary',summary)
