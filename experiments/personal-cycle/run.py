"""Crossed onset cycle forecasts, exploratory on reused dates."""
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
    ticks[i] = (w,k,n),start+sum(gaps),log(fmean(gaps)),(r["REC"],sections.get(i)),depth

starts = {i:float(r['TsTo']) for i,r in meta.items()}
key = {i:(r['Tag'],r['REC'],sections.get(i)) for i,r in meta.items()}
day = {i:dates[r['Tag']] for i,r in meta.items()}
order = {tag:[i for s,i in sorted(seq)] for tag,seq in sorted(series.items())}
links = {}
for seq in order.values():
    for a,b in zip(seq,seq[1:]):
        if a in ticks and b in ticks and ticks[a][0][0]==ticks[b][0][0]:
            g = starts[b]-ticks[a][1]
            if g>0 and starts[b]-starts[a]<=15:
                if key[a]==key[b]:
                    links[b] = g


def distant(t,s):
    return abs((date.fromisoformat(t)-date.fromisoformat(s)).days)>1


other = defaultdict(list)
for i,r in meta.items():
    if r['Whale']=='2':
        other[key[i]].append(starts[i])
cells = defaultdict(list)
windows = []
risk = Counter()
for tag,seq in order.items():
    for j,i in enumerate(seq):
        if i not in ticks:
            continue
        t = starts[i]
        w,k,_ = ticks[i][0]
        prior = sorted(v for v in other[key[i]] if v<t)
        active = bool(prior and t-prior[-1]<=10)
        cue = i in links and active and len(prior)>=2 and 0<prior[-1]-prior[-2]<=15
        nxt = seq[j+1] if j+1<len(seq) else None
        if i in links:
            risk[bool(cue),nxt in links] += 1
        if nxt not in links:
            continue
        y = log(starts[nxt]-t)
        contexts = {'depth':float(depths[i]['depth_m'])>=20,'active':active}
        if depths[i]['vertical_ms']:
            contexts['speed'] = abs(float(depths[i]['vertical_ms']))>=.5
        for name,state in contexts.items():
            cells[name,day[i],w,k,int(state)].append(y)
        print('source',i,nxt,day[i],w,k,y,*(int(v) for v in contexts.values()))
        if cue:
            x = log(t-starts[seq[j-1]])
            z = log(prior[-1]-prior[-2])
            windows.append((day[i],w,tag,i,x,z,y))
            print('window',i,x,z,y)


def evaluate(label,rows):
    # tuples of ID, date, outcome, baseline, candidate, control[, sham]
    daily = defaultdict(list)
    for w,d,y,*pred in rows:
        daily[w,d].append(np.abs(np.array(pred)-y)**(2 if label.startswith('pull') else 1))
    if not daily:
        print('score',label,'empty')
        return
    dateset = sorted({d for w,d in daily})
    animals = sorted({w for w,d in daily})
    per = {key:np.mean(v,0) for key,v in daily.items()}

    def means(drop=None):
        return {w:np.mean([v for (u,d),v in per.items() if w==u and d!=drop],0)
                for w in animals if any(u==w and d!=drop for u,d in per)}

    def gains(v):
        return np.delete(v,1)-v[1]

    full = means()
    for (w,d),v in sorted(per.items()):
        print('date',label,w,d,len(daily[w,d]),*v)
    for w,v in full.items():
        print('id',label,w,*v)
    total = np.array(list(full.values()))
    print('score',label,len(rows),len(full),len(dateset),*total.mean(0),
          'wins',*(np.array([gains(v) for v in total])>0).sum(0))
    for group,parts in [('ID',[[v for u,v in full.items() if w!=u] for w in animals]),
                        ('date',[list(means(d).values()) for d in dateset])]:
        delta = [gains(np.mean(p,0)) for p in parts if p]
        if delta:
            print('delete',label,group,*np.min(delta,0),'to',*np.max(delta,0))


def allowed(d,s,mode):
    return distant(d,s) and (mode!='past' or s<d)


def cross(task,setting,mode):
    label = '-'.join([task,setting,mode])
    pool = [(d,w,k,b,median(v)) for (name,d,w,k,b),v in cells.items()
            if setting==name and len(v)>=(3 if mode=='dense' else 1)
            and (mode!='omit' or w!='5151')]
    rows = []
    for d,w,k,b,y in sorted(pool):
        ref = [(s,u,c,r) for s,u,h,c,r in pool if h==k and allowed(d,s,mode)]
        if mode=='paired':
            both = {s for s,u,c,r in ref if u==w and c==b} & {s for s,u,c,r in ref if u==w and c!=b}
            ref = [v for v in ref if v[0] in both]
        opposite = [r for s,u,c,r in ref if u==w and c!=b]
        if task=='free':
            choices = [[r for s,u,c,r in ref if u!=w and c==b],opposite,
                       [r for s,u,c,r in ref if u!=w and c!=b]]
        else:
            choices = [opposite,[r for s,u,c,r in ref if u==w and c==b],
                       [r for s,u,c,r in ref if u==w]]
        if all(choices):
            rows.append((w,d,y,*map(median,choices)))
            print('cell',label,k,b,*rows[-1])
    evaluate(label,rows)


def pull(mode):
    pool = [r for r in windows if not (mode=='omit' and r[1]=='5151'
                                       or mode=='tag' and r[2]=='sw106a')]
    byday = defaultdict(list)
    for d,w,tag,i,x,z,y in pool:
        byday[d].append((i,z))
    sham = {i:v[j-1][1] for v in byday.values() for j,(i,_) in enumerate(v)}

    def slope(train,shift=False):
        count = Counter(r[0] for r in train)
        num = den = 0.
        for d,w,tag,i,x,z,y in train:
            cue = (sham[i] if shift else z)-x
            num += cue*(y-x)/count[d]
            den += cue**2/count[d]
        return min(1.,max(0.,num/den)) if den else 0.

    rows = []
    for d,w,tag,i,x,z,y in pool:
        train = [r for r in pool if allowed(d,r[0],mode)]
        own = [r for r in train if r[1]==w]
        if len(own)<3 or mode=='shiftable' and len(byday[d])<2:
            continue
        a,b,c = slope(own),slope(train),slope(own,True)
        rows.append((w,d,y,x,x+a*(z-x),x+b*(z-x),x+c*(sham[i]-x)))
        print('fit',mode,i,a,b,c,*rows[-1])
    evaluate('pull-'+mode,rows)


print('risk',risk)
for task in ['free','pull','memory']:
    if task=='pull':
        for mode in ['main','past','omit','tag','shiftable']:
            pull(mode)
    else:
        for setting in ['depth','active','speed']:
            for mode in ['main','past','omit','dense']+(['paired'] if task=='memory' else []):
                cross(task,setting,mode)


def single(task):
    rows = []
    for (name,d,w,k,b),ys in cells.items():
        if name!='depth':
            continue
        errors = defaultdict(list)
        for (setting,s,u,h,c),vs in cells.items():
            if setting==name and h==k and distant(d,s):
                errors[w==u,b==c].append(fmean(abs(a-r) for a in ys for r in vs))
        if task=='free':
            groups = [errors[False,True],errors[True,False],errors[False,False]]
        else:
            groups = [errors[True,False],errors[True,True],errors[True,False]+errors[True,True]]
        if all(groups):
            rows.append((w,d,0,*map(fmean,groups)))
    evaluate(task+'-one',rows)


def shrinkage():
    data = []
    for d in sorted({r[0] for r in windows}):
        block = [r for r in windows if r[0]==d]
        data.extend([(*r,block[j-1][5]) for j,r in enumerate(block)])
    output = []
    for d,w,_,i,x,z,y,rot in data:
        train = [r for r in data if distant(r[0],d)]
        if sum(r[1]==w for r in train)<3:
            continue
        freq = Counter(r[0] for r in train)
        wt = np.array([1/freq[r[0]] for r in train])
        X,Z,Y,R = np.array([r[4:] for r in train]).T
        mu = np.average(Y,weights=wt)

        def forecast(v,t):
            h = v-X
            den = (wt*h)@h
            weight = np.clip((wt*h)@(Y-X)/den,0,1) if den else 0
            return x+weight*(t-x)

        A = np.column_stack([np.ones(len(X)),X])
        coef = np.linalg.lstsq(A*np.sqrt(wt[:,None]),Y*np.sqrt(wt),rcond=None)[0]
        output.append((w,d,y,forecast(mu,mu),forecast(Z,z),forecast(R,rot),coef@[1,x]))
    evaluate('pull-shrink',output)


single('free')
single('memory')
shrinkage()


def conditional():
    rows = []
    for d in sorted({v[0] for v in windows}):
        subset = [v for v in windows if v[0]==d]
        for j,(_,w,tag,i,x,z,y) in enumerate(subset):
            age = starts[i]-max(t for t in other[key[i]] if t<starts[i])
            rows.append((d,w,y,[1,x,ticks[i][1]-starts[i],float(depths[i]['depth_m']),
                                 abs(float(depths[i]['vertical_ms'])),age,z,subset[j-1][5],z*x]))
    F = np.array([r[3] for r in rows])
    Y = np.array([r[2] for r in rows])
    output = []
    for d in sorted({v[0] for v in rows}):
        train = [i for i,r in enumerate(rows) if distant(r[0],d)]
        counts = Counter(rows[i][0] for i in train)
        ids = Counter(rows[i][1] for i in train)
        wt = np.sqrt([1/counts[rows[i][0]] for i in train])
        test = [i for i,r in enumerate(rows) if r[0]==d and ids[r[1]]>=3]
        preds = []
        for add in [[],[6],[7],[6,8]]:
            X = F[:,list(range(6))+add]
            beta = np.linalg.lstsq(X[train]*wt[:,None],Y[train]*wt,rcond=None)[0]
            preds.append(X[test]@beta)
        for i,p in zip(test,zip(*preds)):
            output.append((rows[i][1],d,Y[i],*p))
    evaluate('pull-conditional',output)


conditional()


def frozen_update():
    """Second reconstruction of the forward audit with float onsets."""
    prev = {i:j for ids in order.values() for j,i in zip(ids,ids[1:])}
    grouped = defaultdict(list)
    source = defaultdict(list)
    for i,r in meta.items():
        if r['Whale']=='2':
            source[key[i]].append((starts[i],i))
    for d,w,tag,i,x,z,y in windows:
        if prev[i] in links:
            grouped[key[i]].append((d,w,i,x,z,y))
    rows = []
    for group,events in grouped.items():
        if len(events)<2:
            continue
        times = sorted(source[group])
        for j,(d,w,i,x,z,y) in enumerate(events):
            t = starts[i]
            last = starts[prev[i]]
            now = [a for a in times if a[0]<t][-2:]
            past = [a for a in times if a[0]<last][-2:]
            donor = starts[events[j-1][2]]
            same = now==[a for a in times if a[0]<donor][-2:]
            fresh = sum(a[0]>last for a in now)
            old = None
            if fresh and len(past)==2 and last-past[1][0]<=10 and 0<past[1][0]-past[0][0]<=15:
                old = log(past[1][0]-past[0][0])
            f = [1,x,ticks[i][1]-t,float(depths[i]['depth_m']),abs(float(depths[i]['vertical_ms'])),
                 t-now[-1][0],log(last-starts[prev[prev[i]]]),z,events[j-1][4]]
            rows.append((d,w,i,f,y,old,same,fresh))
    for d in sorted({r[0] for r in rows}):
        train = [r for r in rows if r[0]<d and distant(d,r[0])]
        counts = Counter(r[0] for r in train)
        ids = Counter(r[1] for r in train)
        test = [r for r in rows if r[0]==d and ids[r[1]]>=3]
        if not test:
            continue
        fits = []
        for add in [[],[7],[8]]:
            X = np.array([r[3] for r in train])[:,list(range(7))+add]
            H = X.T/np.array([counts[r[0]] for r in train])
            fits.append(np.linalg.solve(H@X,H@np.array([r[4] for r in train])))
        for _,w,i,f,y,old,same,fresh in test:
            base,current,rotated = fits
            err = [(base@f[:7]-y)**2,(current@f[:8]-y)**2,(rotated@(f[:7]+[f[8]])-y)**2]
            if old is not None:
                err.append((current@(f[:7]+[old])-y)**2)
            print('update',i,same,fresh,*err)


frozen_update()
