"""Three conditional next-coda forecasts on previously explored tag dates."""
from collections import Counter, defaultdict
from datetime import date
from math import log
from pathlib import Path
from runpy import run_path
from statistics import fmean, median
import csv
import hashlib
import sys
import numpy as np

root = Path(sys.argv[1])
exp = Path(__file__).resolve().parents[1]
load = run_path(str(exp/'half-second/sections.py'))
meta = load['rows'](root/'roles.csv','17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
original = load['rows'](root/'dialogues.csv','1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2')
sections = load['crosswalk'](meta,original)
def table(path):
    with path.open(encoding='utf-8-sig') as stream:
        return list(csv.DictReader(stream))


depthfile = exp/'galapagos-ocean/extensions/dominica/retag_context.csv'
assert hashlib.sha256(depthfile.read_bytes()).hexdigest()=='dbd6385981db117d575a95a392780383fd48b57b8f88bed53fe865ec57a45eda'
assert hashlib.sha256((root/'roles.csv').read_bytes()).hexdigest()=='17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
depths = {int(x['row']):x for x in table(depthfile)}
dates = {'sw'+v[5:]:r['date'] for r in table(exp.parent/'tools/encounters.csv')
         for v in r['views'].split() if v.startswith('S19A:')}
ticks = {}
series = defaultdict(list)
for i,r in meta.items():
    if r['Whale']!='1':
        continue
    tag = r['Tag']
    start = float(r['TsTo'])
    series[tag].append((start,i))
    d = depths[i]
    assert d['tag']==tag
    if not r['Focal'].startswith('1') or d['motion']!='ok' or d['dual_credit']!='0' or not d['depth_m']:
        continue
    u,w,k,n = r['Unit'],r['IDN'],r['guy_coda_type'],int(r['nClicks'])
    if not (len(u)==1 and u.isalpha() and len(w)==4 and w.isdigit() and 0<int(w)<9999
            and k and 'NOISE' not in k and 3<=n<=41):
        continue
    gaps = [float(r[f'ICI{j}']) for j in range(1,n)]
    if min(gaps)<=0:
        continue
    depth = sum(float(d['depth_m'])>=v for v in (20,40))
    tail = log(fmean(gaps[-2:])/fmean(gaps[:-2])) if n>=5 else None
    ticks[i] = (w,k,n),start+sum(gaps),log(fmean(gaps)),(r['REC'],sections.get(i)),depth,tail


def panel(test,capped=True):
    out = []
    for tag,seq in sorted(series.items()):
        order = [i for t,i in sorted(seq)]
        cap = Counter()
        for j,i in enumerate(order):
            if i not in ticks or not j:
                continue
            key,_,y,rec,depth,_ = ticks[i]
            seqids = order[max(0,j-(5 if test=='memory' else 1)):j+1]
            if test=='memory' and len(seqids)<6:
                continue
            if any(h not in ticks or ticks[h][0]!=key for h in seqids):
                continue
            gaps = [float(meta[b]['TsTo'])-ticks[a][1] for a,b in zip(seqids,seqids[1:])]
            if min(gaps)<=0:
                continue
            g = gaps[-1]
            prev = order[j-1]
            _,_,p,_,band,tail = ticks[prev]
            earlier = [ticks[h] for h in order[:j-1] if h in ticks and ticks[h][0]==key
                       and ticks[h][1]<float(meta[prev]['TsTo'])]
            if test!='memory' and len(earlier)<2:
                continue
            if test=='jump' and tail is None:
                continue
            bucket = sum(g>=t for t in (5,15,60,300))
            group = bucket if test=='reset' else 0
            cap[group]+=1
            if capped and cap[group]>(10 if test=='reset' else 20):
                continue
            same = all(ticks[h][3]==rec for h in seqids)
            row = dict(day=dates[tag],i=i,prev=prev,p=p,y=y,g=g,bucket=bucket,
                       same=same,band=depth==band)
            if test=='memory':
                row['history'] = [ticks[h][2] for h in seqids[:-1][::-1]]
            else:
                m = median(x[2] for x in earlier)
                row['m'] = m
                if test=='jump':
                    row['y'] = int(abs(p-y)>=log(1.15))
                    row['features'] = [p,p-m,abs(p-m),key[2],band,int(key[1]=='1+1+3'),
                                       int(key[1]=='5R1'),tail,abs(tail-median(x[5] for x in earlier))]
            out.append(row)
    return out


def days_apart(a,b):
    return abs((date.fromisoformat(a)-date.fromisoformat(b)).days)>1


def evaluate(test,rows,names,compare):
    for label,subset in [('all',rows),('rec',[r for r in rows if r['same']]),
                         ('rec-depth',[r for r in rows if r['same'] and r['band']])]:
        byday = defaultdict(list)
        for r in subset:
            byday[r['day']].append(r['loss'])
        if not byday:
            continue
        daily = np.array([np.mean(v,axis=0) for v in byday.values()])
        print('score',test,label,len(subset),len(daily),dict(zip(names,daily.mean(0).tolist())))
        for a,b in compare:
            dif = daily[:,names.index(b)]-daily[:,names.index(a)]
            sums = np.array([0.])
            for v in dif:
                sums = np.r_[sums+v,sums-v]
            print('gain',label,a,b,dif.mean(),sum(dif>0),
                  min((dif.sum()-dif)/(len(dif)-1)) if len(dif)>1 else None,
                  np.mean(sums>=sum(dif)-1e-12))


grid = [2,5,10,20,30,60,120,300,600,1800,3600]


def fit(test,rows,capped=True):
    days = sorted({r['day'] for r in rows})
    selection = {}
    for day in days:
        train = [r for r in rows if days_apart(day,r['day'])]
        testrows = [r for r in rows if r['day']==day]
        counts = Counter(r['day'] for r in train)
        w = np.array([1/counts[r['day']] for r in train])
        if test=='jump':
            feats = np.array([r['features'] for r in train])
            ave = np.average(feats,axis=0,weights=w)
            sd = np.sqrt(np.average((feats-ave)**2,axis=0,weights=w))
            sd[sd<1e-12] = 1
            z = (feats-ave)/sd
            y = np.array([r['y'] for r in train])
            intercept = np.average(y,weights=w)
            for r in testrows:
                r['pred'] = [intercept]
            for k in (7,9):
                X = z[:,:k]
                coef = np.linalg.solve((X.T*w)@X+.5*np.eye(k),(X.T*w)@(y-intercept))
                for r in testrows:
                    pred = intercept+((r['features']-ave)/sd)[:k]@coef
                    r['pred'].append(float(np.clip(pred,0,1)))
        else:
            choices = []
            for start,end in ([(0,5)] if test=='memory' else [(0,5),(5,16),(16,27)]):
                losses = [[abs(x-r['y']) for x in r['candidates'][start:end]] for r in train]
                choices.append(start+int(np.argmin(np.average(losses,axis=0,weights=w))))
            for r in testrows:
                if test=='reset':
                    selection[day] = grid[choices[1]-5]
                    indices = [4,0,*choices]
                else:
                    indices = [0,1,2,3,4,5,*choices]
                r['pred'] = [r['candidates'][j] for j in indices]
            print('chosen',test,day,*choices)
        for r in testrows:
            r['loss'] = [abs(v-r['y'])**(2 if test=='jump' else 1) for v in r['pred']]
            print('case' if capped else 'uncapped',test,day,r['i'],r['prev'],r['g'],r['y'],*r['pred'])
    if selection:
        print('cuts',selection,'straddle',sum(len({r['g']>=t for r in rows if r['day']==d})==2
                                              for d,t in selection.items()))


for capped in (True,False):
    print('panel',capped)
    rows = panel('reset',capped)
    for r in rows:
        weights = [0,.25,.5,.75,1]+[int(r['g']<t) for t in grid]+[2**(-r['g']/t) for t in grid]
        r['candidates'] = [r['m']+w*(r['p']-r['m']) for w in weights]
    fit('reset',rows,capped)
    evaluate('reset',rows,['last','median','mix','hard','smooth'],[('hard',b) for b in ('last','mix','smooth')])
    for j in range(5):
        bins = defaultdict(list)
        for r in rows:
            if r['bucket']==j:
                bins[r['day']].append(r['loss'])
        if bins:
            print('bin',j,sum(map(len,bins.values())),len(bins),np.mean([np.mean(z,axis=0) for z in bins.values()],axis=0))

    long = [r for r in rows if r['g']>=60]
    evaluate('long',long,['last','median','mix','hard','smooth'],[('hard','last'),('hard','smooth')])
    print('long-REC',Counter((r['bucket'],r['same']) for r in long))

    rows = panel('memory',capped)
    for r in rows:
        h = r['history']
        r['candidates'] = [fmean(h[:k]) for k in range(1,6)]+[float(np.average(h,weights=[16,8,4,2,1]))]
    fit('memory',rows,capped)
    evaluate('memory',rows,['k1','k2','k3','k4','k5','geo','chosen'],
             [('chosen','k1'),('geo','k1'),('k2','k1')])

    rows = panel('jump',capped)
    fit('jump',rows,capped)
    print('events',sum(r['y'] for r in rows),len(rows))
    evaluate('jump',rows,['constant','prior','tail'],[('tail','prior'),('prior','constant')])

for j in range(5):
    sub = defaultdict(list)
    for r in panel('reset'):
        if r['bucket']==j and r['same'] and r['band']:
            sub[r['day']].append(abs(r['p']-r['y']))
    print('matched',j,sum(map(len,sub.values())),len(sub),fmean(map(fmean,sub.values())) if sub else None)

memory = panel('memory')
slopes = [0,-.5,-.25,.25,.5]
for r in memory:
    x,y = r['history'][:2]
    r['errors'] = [abs(r['y']-x-b*(x-y)) for b in slopes]
for day in sorted({r['day'] for r in memory}):
    train = defaultdict(list)
    for r in memory:
        if days_apart(day,r['day']):
            train[r['day']].append(r['errors'])
    pick = np.argmin(np.mean([np.mean(v,axis=0) for v in train.values()],axis=0))
    print('slope',day,slopes[pick])
    for r in memory:
        if day==r['day']:
            r['loss'] = [r['errors'][0],r['errors'][pick]]
evaluate('trend',memory,['last','slope'],[('slope','last')])

cells = defaultdict(lambda:defaultdict(list))
for r in panel('reset'):
    if r['same'] and r['band']:
        key,_,_,rec,band,_ = ticks[r['i']]
        cells[r['day'],meta[r['i']]['Tag'],rec,band,key][r['bucket']].append(abs(r['p']-r['y']))
for j in range(1,5):
    paired = defaultdict(list)
    for (day,tag,rec,band,key),v in cells.items():
        if 0 in v and j in v:
            paired[day].append([fmean(v[0]),fmean(v[j])])
    print('paired',j,sum(map(len,paired.values())),len(paired))
    if paired:
        daily = np.array([np.mean(v,axis=0) for v in paired.values()])
        dif = daily[:,1]-daily[:,0]
        print('within',j,daily.mean(0),sum(dif>0),min((sum(dif)-dif)/(len(dif)-1)) if len(dif)>1 else None)

for variant in ('all','first','other','clipped'):
    pool = defaultdict(lambda:defaultdict(list))
    for r in panel('reset',variant!='all'):
        if not (r['same'] and r['band']):
            continue
        key,_,_,rec,band,_ = ticks[r['i']]
        if variant=='other' and key[1]=='1+1+3':
            continue
        errors = pool[r['day'],meta[r['i']]['Tag'],rec,band,key][r['bucket']]
        if variant=='first' and errors:
            continue
        error = abs(r['p']-r['y'])
        errors.append(min(error,log(1.15)) if variant=='clipped' else error)
    bydate = defaultdict(list)
    for key,v in pool.items():
        if 0 in v and 1 in v:
            bydate[key[0]].append([fmean(v[0]),fmean(v[1])])
    if bydate:
        daily = np.array([np.mean(v,axis=0) for v in bydate.values()])
        print('variant',variant,sum(map(len,bydate.values())),len(daily),daily.mean(0),
              sum(daily[:,0]<daily[:,1]))
    else:
        print('variant',variant,0)

both = panel('reset',False)
eligible = {r['i']:r for r in both if r['same'] and r['band']}
pairs = defaultdict(lambda:defaultdict(list))
checks = defaultdict(lambda:defaultdict(list))
used = set()
for i,r in eligible.items():
    key,_,_,rec,band,_ = ticks[i]
    cell = r['day'],meta[i]['Tag'],rec,band,key
    lag = float(meta[i]['TsTo'])-float(meta[r['prev']]['TsTo'])
    if lag<15:
        pairs[cell][lag>=5].append(abs(r['y']-r['p']))
    q = eligible.get(r['prev'])
    if not q or {r['bucket'],q['bucket']}!={0,1}:
        continue
    ids = (q['prev'],q['i'],i)
    short,longer = sorted([q,r],key=lambda v:v['g'])
    errors = [abs(v['y']-v['p']) for v in (short,longer)]
    direction = 'short-first' if q['g']<5 else 'long-first'
    print('triple',*ids,direction,*errors)
    checks['both'][cell].append(errors)
    checks[direction][cell].append(errors)
    if used.isdisjoint(ids):
        checks['disjoint'][cell].append(errors)
        used.update(ids)
for cell,v in pairs.items():
    if len(v)==2:
        checks['onsets'][cell].append([fmean(v[False]),fmean(v[True])])
for name,g in checks.items():
    daily = defaultdict(list)
    for cell,v in g.items():
        daily[cell[0]].append(np.mean(v,axis=0))
    a = np.array([np.mean(x,axis=0) for x in daily.values()])
    print('direction',name,sum(map(len,g.values())),len(g),len(a),a.mean(0),sum(a[:,0]<a[:,1]))
