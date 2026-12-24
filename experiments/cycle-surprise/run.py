"""Onset cycle forecasts. Output every held-out opportunity."""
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


def depth(i):
    return float(depths[i]['depth_m'])


blocks = defaultdict(list)
for i in meta:
    blocks[key[i]].append((starts[i],meta[i]['Whale']))
tasks = defaultdict(list)
cells = defaultdict(list)
for tag,seq in order.items():
    for j,d in enumerate(seq):
        if d not in links:
            continue
        c = seq[j-1]
        w,k,_ = ticks[c][0]
        cells[day[c],w,k].append(log(starts[d]-starts[c]))
        if j<3 or any(i not in links for i in seq[j-2:j]):
            continue
        a,b = seq[j-3:j-1]
        periods = [log(starts[y]-starts[x]) for x,y in [(a,b),(b,c),(c,d)]]
        shock = abs(periods[2]-fmean(periods[:2]))
        t,end = starts[d],ticks[d][1]
        times = blocks[key[d]]
        other = [s for s,r in times if r=='2']
        base = periods+[end-t,ticks[d][0][2],int(k!=ticks[d][0][1]),depth(d),
                       abs(depth(d)-depth(c))/(t-starts[c]),sum(starts[c]<s<=end for s in other)]

        def record(task,y,last,x=base,extra=(shock,)):
            tasks[task].append((day[d],tag,j-3,last,d,int(y) if task!='return' else y,x,extra))

        if max(times)[0]>end+8:
            record('gap',not any(end<s<=end+8 for s,r in times),j)
        if j+1==len(seq) or seq[j+1] not in links:
            continue
        e = seq[j+1]
        record('type',ticks[e][0][1]!=ticks[d][0][1],j+1)
        record('depth',abs(depth(e)-depth(d))>=5,j+1)
        if end<=t+2<starts[e]:
            seen = [s-t for s in other if t<s<=t+2]
            record('return',log(starts[e]-t),j+1,
                   base+[shock,sum(end<s<=t+2 for s in other)],
                   [int(bool(seen)),max(seen,default=0)/np.exp(fmean(periods))])


def summarize(name,rows):
    means = {}
    for dt in sorted(set(t for t,_ in rows)):
        subset = [x for t,x in rows if t==dt]
        means[dt] = np.mean(subset,axis=0)
        print('date',name,dt,len(subset),*means[dt])
    m = np.array(list(means.values()))
    if len(m)<2:
        print('insufficient',name,len(m))
        return
    gain = m[:,0]-m[:,1]
    deleted = (gain.sum()-gain)/(len(m)-1)
    largest = Counter(t for t,_ in rows).most_common(1)[0][0]
    print('summary',name,len(rows),len(m),*m.mean(0),'wins',sum(gain>0),
          'range',min(deleted),max(deleted),'drop',largest,deleted[list(means).index(largest)])


def forecast(name, diagnostic=False):
    rows = tasks[name]
    days = np.array([r[0] for r in rows])
    y = np.array([r[5] for r in rows])
    x = np.array([r[6] for r in rows])
    z = np.array([r[7] for r in rows])
    if diagnostic:
        prior = {}
        for seq in order.values():
            for c,d in zip(seq,seq[1:]):
                prior[d] = sum(starts[c]<s<=starts[d] and r=='2' for s,r in blocks[key[d]])
        x = np.column_stack([x[:,:8],[prior[r[4]] for r in rows],x[:,9]])
    placebo = z.copy()
    for dt in set(days):
        placebo[days==dt] = np.roll(z[days==dt],1,axis=0)
    all_loss,thin = [],[]
    positive = 0
    for dt in sorted(set(days)):
        train = np.array([distant(s,dt) for s in days])
        ix = np.where(days==dt)[0]
        freq = Counter(days[train])
        wt = np.array([1/freq[s] for s in days[train]])
        avg = np.average(y[train],weights=wt)

        def fit(features):
            v = features[train]
            mu = np.average(v,axis=0,weights=wt)
            sd = np.sqrt(np.average((v-mu)**2,axis=0,weights=wt))
            q = (features-mu)/np.where(sd<1e-10,1,sd)
            h = q[train].T*wt
            beta = np.linalg.solve(h@q[train]+.5*np.eye(len(mu)),h@(y[train]-avg))
            return avg+q[ix]@beta,beta[-1]

        ref,_ = fit(x)
        alt,slope = fit(np.column_stack([x,z]))
        sham,_ = fit(np.column_stack([x,placebo]))
        positive += int(slope>0)
        vals = np.column_stack([ref,alt,sham,np.full(len(ix),avg)])
        if name=='return':
            vals = np.column_stack([vals,x[ix,:3].mean(1)])
        else:
            vals = vals.clip(0,1)
        if diagnostic:
            presence,_ = fit(np.column_stack([x,z[:,0]]))
            vals = np.column_stack([ref,alt,presence])
        last = defaultdict(lambda:-1)
        for i,p in zip(ix,vals):
            _,tag,left,right,d,_,features,extra = rows[i]
            loss = dt,(p-y[i])**2
            all_loss.append(loss)
            if left>last[tag]:
                thin.append(loss)
                last[tag] = right
            print('diagnostic' if diagnostic else 'case',name,d,dt,y[i],*p,slope,*features,*extra)
    if diagnostic:
        name = 'prior'
    print('positive',name,positive,'sum',y.sum())
    summarize(name,all_loss)
    summarize(name+'-thin',thin)


for test in ['type','gap','depth']:
    forecast(test)
values = {key:median(v) for key,v in cells.items() if len(v)>=3}
losses,ids = [],defaultdict(list)
for (dt,w,k),y in sorted(values.items()):
    pool = [(u,v) for (s,u,h),v in values.items() if h==k and distant(dt,s)]
    own = [v for u,v in pool if u==w]
    group = [v for u,v in pool if u!=w]
    if own and group:
        print('id',dt,w,k,y,median(group),median(own))
        error = np.abs(np.array([median(group),median(own)])-y)
        losses.append((dt,error))
        ids[w].append(error[0]-error[1])
print('pairs',len(links),len(cells),len(values))
for w in ids:
    print('animal',w,len(ids[w]),fmean(ids[w]))
summarize('id',losses)
forecast('return')

print('equal-id',fmean(fmean(v) for v in ids.values()))
for drop in sorted({w for _,w,_ in values}):
    kept = []
    for (dt,w,k),y in sorted(values.items()):
        if w==drop:
            continue
        pool = [(u,v) for (s,u,h),v in values.items() if h==k and u!=drop and distant(dt,s)]
        own = [v for u,v in pool if u==w]
        group = [v for u,v in pool if u!=w]
        if own and group:
            kept.append((dt,np.abs(np.array([median(group),median(own)])-y)))
    summarize('without-'+drop,kept)

forecast('return',True)
