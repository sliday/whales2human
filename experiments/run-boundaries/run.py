"""Gap shape, run position and history before another marked start."""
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
cross = {}
for seq in order.values():
    for a,b in zip(seq,seq[1:]):
        if a in ticks and b in ticks and ticks[a][0][0]==ticks[b][0][0]:
            g = starts[b]-ticks[a][1]
            if g>0:
                cross[b] = g
                if key[a]==key[b]:
                    links[b] = g
                    print('gap',day[b],a,b,g)


def distant(t,s):
    return abs((date.fromisoformat(t)-date.fromisoformat(s)).days)>1


grid = np.arange(1001)/100-4
for name,source,bw in [('main',links,.30),('narrow',links,.20),('wide',links,.45),('cross',cross,.30)]:
    dateset = sorted({day[b] for b in source})
    z = np.log(list(source.values()))
    stamps = np.array([day[b] for b in source])
    densities = np.exp(-.5*((grid[:,None]-z)/bw)**2)
    def valley(omit):
        use = [t for t in dateset if not omit or distant(t,omit)]
        w = sum((stamps==t)/sum(stamps==t) for t in use)/len(use)
        f = densities@w
        peaks = np.where((f[1:-1]>f[:-2])&(f[1:-1]>f[2:])&(f[1:-1]>=.2*f.max()))[0]+1
        sides = [peaks[grid[peaks]<log(5)],peaks[grid[peaks]>log(5)]]
        pos = [round(float(np.exp(grid[p])),3) for p in peaks]
        if not all(len(v) for v in sides):
            return False,pos
        a,b = [s[np.argmax(f[s])] for s in sides]
        j = a+np.argmin(f[a:b+1])
        ratio = f[j]/min(f[a],f[b])
        frac = w[z<=grid[j]].sum()
        ok = ratio<=.8 and .1<=frac<=.9 and abs(grid[j]-log(5))<=log(1.5)
        return bool(ok),pos,float(np.exp(grid[j])),ratio,frac
    print('density',name,len(z),len(dateset),valley(None),sum(valley(t)[0] for t in dateset))
    if name=='main':
        print('quantiles',np.quantile(np.exp(z),[.1,.25,.5,.75,.9,.95,.99]),'atleast5',sum(z>=log(5)))


def runs(cut):
    for seq in order.values():
        chain = []
        for i in seq:
            if i not in links or links[i]>=cut:
                if chain:
                    yield chain,chain[0] in links and i in links
                chain = []
            if i in ticks:
                chain.append(i)
        if chain:
            yield chain,False


def sign(delta,two=False):
    vals = np.array([0.])
    for x in delta:
        vals = np.r_[vals+x,vals-x]
    if two:
        return np.mean(abs(vals)>=abs(sum(delta))-1e-12)
    return np.mean(vals>=sum(delta)-1e-12)


for cut in (5,3,8):
    for mode in ('complete','type','edges'):
        positions = defaultdict(list)
        for ids,complete in runs(cut):
            if len(ids)<3 or (mode!='edges' and not complete):
                continue
            if mode=='type' and len({ticks[i][0][1] for i in ids})!=1:
                continue
            x = np.array([[ticks[i][2],ticks[i][0][2]] for i in ids])
            result = np.array([x[0],x[1:-1].mean(0),x[-1]])
            positions[day[ids[0]]].append(result)
            if cut==5 and mode=='edges':
                print('chain',int(complete),','.join(map(str,ids)),*result.flatten())
        print('position',cut,mode,sum(map(len,positions.values())),len(positions))
        if positions:
            daily = np.array([np.mean(v,axis=0) for v in positions.values()])
            delta = daily[:,2]-daily[:,1]
            print('means',daily.mean(0).flatten(),sign(delta[:,0]),sign(delta[:,1],True))

blocks = defaultdict(list)
for i,r in meta.items():
    blocks[key[i]].append((starts[i],i,int(r['Whale'])))
for v in blocks.values():
    v.sort()


def anchors(cut,limit,detail=False):
    used = Counter()
    for ids,_ in runs(cut):
        for j,i in enumerate(ids):
            if not j:
                continue
            (_,k,n),t,pace,_,_ = ticks[i]
            block = blocks[key[i]]
            if block[-1][0]<t+3 or any((s,h)>(starts[i],i) and s<=t and a==1 for s,h,a in block):
                continue
            recent = [s for s,h,a in block if a==2 and t-15<=s<=t]
            if not recent:
                continue
            tag,rec,_ = key[i]
            if limit and (used[key[i]]>=12 or used[tag]>=40):
                continue
            used[key[i]]+=1
            used[tag]+=1
            nxt = min((s for s,h,a in block if s>t and a==1),default=float('inf'))
            y = int(any(t<s<=t+3 and s<nxt and a==2 for s,h,a in block))
            age = t-recent[-1]
            period = recent[-1]-recent[-2] if len(recent)>=2 else 15
            last = [pace,n,log(t-starts[i]),int(k=='1+1+3'),int(k=='5R1')]
            timing = [age,age**2,len(recent),period,abs(age-period),links[i],
                      sum(t-15<=s<=t and a==1 for s,h,a in block)]
            run = [log(j+1),log(t-starts[ids[0]]),fmean(ticks[h][2] for h in ids[:j]),
                   fmean(ticks[h][0][2] for h in ids[:j]),fmean(links[h] for h in ids[1:j+1]),
                   fmean(ticks[h][0][1]==k for h in ids[:j])]
            if detail:
                print('anchor',i,day[i],y,','.join(map(str,ids[:j+1])),*last,*timing,*run)
            yield i,day[i],y,last+timing+run


def fit(cases,sets=None,forward=False):
    out = {}
    for d in sorted({r[1] for r in cases}):
        if forward and d<'2015-04-02':
            continue
        train = [r for r in cases if (r[1]<='2015-03-31' if forward else distant(d,r[1]))]
        test = [r for r in cases if d==r[1]]
        freq = Counter(r[1] for r in train)
        w = np.array([1/freq[r[1]] for r in train])
        x = np.array([r[3] for r in train])
        y = np.array([r[2] for r in train])
        z = np.array([r[3] for r in test])
        mu = np.average(x,weights=w,axis=0)
        sd = np.sqrt(np.average((x-mu)**2,weights=w,axis=0))
        sd[sd<1e-12] = 1
        center = np.average(y,weights=w)
        preds = [np.full(len(test),center)]
        for ids in sets or (list(range(5)),list(range(5))+list(range(12,18)),list(range(12)),list(range(18))):
            a = ((x-mu)/sd)[:,ids]
            slope = np.linalg.solve((a.T*w)@a+.5*np.eye(len(ids)),(a.T*w)@(y-center))
            preds.append(np.clip(center+((z-mu)/sd)[:,ids]@slope,0,1))
        for r,v in zip(test,np.array(preds).T):
            out[r[0]] = v
    return out


def report(name,cases,pred):
    daily = defaultdict(list)
    for i,d,y,x in cases:
        daily[d].append((pred[i]-y)**2)
        if name=='main':
            print('pred',i,*pred[i])
    loss = np.array([np.mean(v,axis=0) for v in daily.values()])
    print('response',name,len(cases),sum(r[2] for r in cases),len(loss),loss.mean(0))
    if name=='main':
        for d,row in zip(daily,loss):
            print('date',d,len(daily[d]),row[3]-row[4])
    for a,b in [(1,2),(3,4),(1,4)]:
        delta = loss[:,a]-loss[:,b]
        print('gain',name,a,b,delta.mean()/loss[:,a].mean(),sum(delta>0),
              min((sum(delta)-delta)/(len(delta)-1)),sign(delta))


for name,cut,cap in [('main',5,True),('uncapped',5,False),('short',3,True),('long',8,True)]:
    cases = list(anchors(cut,cap,name=='main'))
    pred = fit(cases)
    report(name,cases,pred)
    if name=='main':
        report('quiet',[r for r in cases if r[3][5]>1],pred)

main = list(anchors(5,True))
firsttag = {d:min(meta[i]['Tag'] for i,t,y,x in main if t==d) for d in {r[1] for r in main}}
single = [r for r in main if meta[r[0]]['Tag']==firsttag[r[1]]]
cols = [list(range(5)),[5,6],list(range(5,10)),list(range(5))+[10,11],
        list(range(10)),list(range(12)),list(range(12))+[14,15,17],list(range(18))]
for label,subset in [('main',main),('single',single),('longquiet',[r for r in main if r[3][5]>1 and r[3][12]>=log(3)])]:
    pred = fit(subset if label=='single' else main,cols)
    daily = defaultdict(list)
    for i,t,y,x in subset:
        daily[t].append((pred[i]-y)**2)
    loss = np.array([np.mean(v,axis=0) for v in daily.values()])
    print('ablation',label,len(subset),len(loss),loss.mean(0))
    for a,b in [(1,2),(1,3),(1,6),(6,7),(6,8)]:
        v = loss[:,a]-loss[:,b]
        print('compare',label,a,b,sum(v>0),sign(v),min((sum(v)-v)/(len(v)-1)))

for earlier in (False,True):
    if earlier:
        links = {i:g+ticks[h][1]-starts[h] for seq in order.values()
                 for h,i in zip(seq,seq[1:]) if (g:=links.get(i)) is not None}
    for homogeneous in (False,True):
        days = defaultdict(list)
        for ids,complete in runs(6 if earlier else 5):
            if complete and len(ids)>=3 and (not homogeneous or len({ticks[i][0][1] for i in ids})==1):
                vals = np.array([[ticks[i][2],ticks[i][0][2]] for i in ids])
                days[day[ids[0]]].append(vals[-1]-vals[1:-1].mean(0))
        if days:
            diff = np.array([np.mean(v,axis=0) for v in days.values()])
            print('position-check',earlier,homogeneous,{d:len(v) for d,v in days.items()},diff.mean(0))

transfer = fit(main,cols,forward=True)
seen = {ticks[i][0][0] for i,d,y,x in main if d<='2015-03-31'}
for novel in (False,True):
    losses = defaultdict(list)
    for i,d,y,x in main:
        if i in transfer and (not novel or ticks[i][0][0] not in seen):
            losses[d].append((transfer[i]-y)**2)
    if losses:
        a = np.array([np.mean(v,axis=0) for v in losses.values()])
        print('transfer',novel,sum(map(len,losses.values())),len(losses),a.mean(0),
              sum(a[:,3]<a[:,1]),sum(a[:,8]<a[:,6]))
    else:
        print('transfer',novel,0)
for j in range(5):
    events = [y for i,d,y,x in main if sum(x[5]>t for t in (1,3,5,8))==j]
    print('age',j,len(events),sum(events))
