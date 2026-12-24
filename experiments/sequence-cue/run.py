"""Compare three completed other-role series with and without order."""
from bisect import bisect_left
from collections import Counter, defaultdict
from datetime import date
from math import log
from pathlib import Path
from runpy import run_path
from typing import NamedTuple
import csv
import sys
import numpy as np

exp = Path(__file__).resolve().parents[1]
root = Path(sys.argv[1])
load = run_path(str(exp/'half-second/sections.py'))
meta = load['rows'](root/'roles.csv','17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
original = load['rows'](root/'dialogues.csv','1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2')
sections = load['crosswalk'](meta,original)


class Call(NamedTuple):
    t: float
    row: int
    end: float
    summary: tuple
    animal: str


def call(t,i,gaps,animal='unknown'):
    if not 2<=len(gaps)<=40 or min(gaps)<=0:
        return Call(t,i,t,(),animal)
    y = log(gaps[-1]*(len(gaps)-1)/sum(gaps[:-1]))
    return Call(t,i,t+sum(gaps),(log(len(gaps)+1),log(sum(gaps)/len(gaps)),y),animal)


blocks = defaultdict(lambda: {1:[],2:[]})
with (exp.parent/'tools/encounters.csv').open() as stream:
    dates = {'sw'+v[5:]:date.fromisoformat(r['date']) for r in csv.DictReader(stream)
             for v in r['views'].split() if v.startswith('S19A:')}
for i,r in meta.items():
    role = int(r['Whale'])
    if role not in (1,2):
        continue
    tag = r['Tag']
    n = int(r['nClicks'])
    gaps = [float(r[f'ICI{j}']) for j in range(1,n)] if 3<=n<=41 else []
    animal = r['IDN'] if r['IDN'] not in ('','0000','9999') else 'unknown'
    k = dates[tag],tag,r['REC'],sections.get(i,'')
    blocks[k][role].append(call(float(r['TsTo']),i,gaps,animal))

for sheet in run_path(str(exp/'may_wearer_join.py'))['load_s04'](root):
    if any(r['focal'] not in (0,1) for r in sheet['rows']):
        print('omit-sheet',sheet['stem'])
        continue
    k = date.fromisoformat(sheet['date']),sheet['stem'],'',''
    for r in sheet['rows']:
        t = sorted(map(float,r['times']))
        if t:
            gaps = list(np.diff(t)) if len(t)==r['size'] else []
            blocks[k][2-int(r['focal'])].append(call(t[0],r['line'],gaps))


def prefix(t,B,A,margin):
    b = bisect_left(B,(t,))
    a = bisect_left(A,(t,))
    if b<2 or a<3:
        return 'short'
    past = B[b-2:b]+A[a-3:a]
    if any(not r.summary or r.end>=t for r in past):
        return 'invalid-or-open'
    ages = [t-r.t for r in past]
    if max(ages)>30 or t-past[-1].end<margin:
        return 'age'
    counts = [b-bisect_left(B,(t-10,)),a-bisect_left(A,(t-10,))]
    last = [v for j in (0,1,4) for v in past[j].summary]
    x = last+ages+counts+[t-past[-1].end]
    u,v,c = (np.array(r.summary) for r in past[2:])
    mean = (u+v)/2
    feats = x+list(mean)+list(abs(v-u))+list(v-u)+list((v-u)*(c-mean))
    return feats,[r.row for r in past]


def build(margin):
    rows,counts = [],Counter()
    for k,streams in sorted(blocks.items()):
        B,A = sorted(streams[1]),sorted(streams[2])
        used = set()
        for target in B:
            t = target.t
            f = prefix(t,B,A,margin)
            assert f==prefix(t,[r for r in B if r.t<t],[r for r in A if r.t<t],margin)
            if isinstance(f,str):
                counts[k[0].year==2018,f] += 1
                continue
            if not target.summary:
                counts[k[0].year==2018,'bad-target'] += 1
                continue
            feats,prior = f
            ids = prior+[target.row]
            accept = used.isdisjoint(ids)
            if accept:
                used.update(ids)
            counts[k[0].year==2018,'scored'] += 1
            rows.append((k[0],k[1],target.row,target.animal,feats,target.summary[2],accept,prior))
            if margin==.1:
                print('locator',k[0],k[1],target.row,*prior,accept,target.animal)
    print('support',margin,counts)
    return rows


def fit(x,y,wt,test):
    mu = np.average(x,axis=0,weights=wt)
    sd = np.sqrt(np.average((x-mu)**2,axis=0,weights=wt))
    sd[sd<1e-10] = 1
    avg = np.average(y,weights=wt)
    z = (x-mu)/sd
    h = z.T*wt
    slope = np.linalg.solve(h@z+.5*np.eye(z.shape[1]),h@(y-avg))
    return avg+((test-mu)/sd)@slope


def evaluate(label,rows,pred,mask,squared=False,detail=False):
    bydate = defaultdict(list)
    for i in np.flatnonzero(mask):
        d = rows[i][0]
        error = abs(pred[i]-rows[i][5])
        bydate[d].append(error**2 if squared else error)
    out = []
    for d,v in bydate.items():
        out.append(np.mean(v,0))
        if detail:
            print('date',label,d,len(v),*out[-1])
    if not out:
        print('empty',label)
        return
    m = np.array(out)
    print('summary',label,sum(map(len,bydate.values())),len(m),*m.mean(0))
    if detail:
        for j,controls in [(1,[0,6,7]),(2,[0,1,4,6,7]),(3,[0,1,2,5,6,7])]:
            for h in controls:
                delta = m[:,h]-m[:,j]
                loo = (sum(delta)-delta)/max(len(delta)-1,1)
                print('gain',label,j,h,np.mean(delta),sum(delta>0),min(loo),max(loo))
    return m.mean(0)


def forecast(rows,mode):
    x = np.array([r[4] for r in rows])
    y = np.array([r[5] for r in rows])
    assert x.shape[1]==29
    days = [r[0] for r in rows]
    may = np.array([d.year==2018 for d in days])
    pred = np.full((len(rows),9),np.nan)
    draws = 199 if mode=='main' else 0
    signs = np.where(np.random.default_rng(2301).random((draws,len(rows)))<.5,-1,1)
    random_pred = np.empty((len(rows),draws))
    for d in sorted(set(days)):
        if mode=='ids' and d.year==2018:
            continue
        test = np.flatnonzero([dt==d for dt in days])
        held = {rows[i][3] for i in test}
        train = np.flatnonzero([dt.year<2018 and abs((dt-d).days)>1 and
                                (mode!='ids' or rows[i][3] not in held) for i,dt in enumerate(days)])
        freq = Counter(days[i] for i in train)
        wt = np.array([1/freq[days[i]] for i in train])
        for j,width in enumerate([17,23,26,29]):
            Z = x[:,:width]
            xx = Z[test]
            if j>=2:
                rev = xx.copy()
                rev[:,23:] *= -1
                xx = np.vstack([xx,rev])
            p = fit(Z[train],y[train],wt,xx)
            pred[test,j] = p[:len(test)]
            if j>=2:
                pred[test,j+2] = p[len(test):]
        pred[test,6] = x[test,5]
        pred[test,7] = np.average(y[train],weights=wt)
        reduced = np.delete(x[:,:17],[6,7,8],axis=1)
        pred[test,8] = fit(reduced[train],y[train],wt,reduced[test])
        for j,sign in enumerate(signs):
            Z = x[:,:26].copy()
            Z[:,23:] *= sign[:,None]
            random_pred[test,j] = fit(Z[train],y[train],wt,Z[test])
    for group,mask in [('dev',~may),('may',may)]:
        if group=='may' and mode=='ids':
            continue
        assert np.isfinite(pred[mask]).all()
        label = mode+'-'+group
        m = evaluate(label,rows,pred,mask,detail=mode=='main')
        if mode!='main' or m is None:
            continue
        evaluate('mse-'+group,rows,pred,mask,True)
        evaluate('disjoint-'+group,rows,pred,mask&np.array([r[6] for r in rows]))
        null = evaluate_null(rows,random_pred,mask)
        print('null',group,sum(null>m[2]),*np.quantile(null,[.025,.5,.975]))
        if group=='dev':
            for animal in sorted({r[3] for r in rows if r[0].year<2018}):
                evaluate('drop-'+animal,rows,pred,mask&np.array([r[3]!=animal for r in rows]))
        for i in np.flatnonzero(mask):
            print('case',*rows[i][:3],y[i],*pred[i])


    return pred


def evaluate_null(rows,pred,mask):
    per = defaultdict(list)
    for i in np.flatnonzero(mask):
        per[rows[i][0]].append(abs(pred[i]-rows[i][5]))
    return np.mean([np.mean(v,axis=0) for v in per.values()],axis=0)



# Dated post-score diagnostics. Only run with an external worksheet folder.
def reuse(rows,pred):
    seen = set()
    for flag,mask in [('first-pair',[]),('same-count',[]),('different-count',[])]:
        for r in rows:
            if flag=='first-pair':
                pair = (r[1],*r[7][2:4])
                mask.append(pair not in seen)
                seen.add(pair)
            else:
                mask.append((r[4][20]==0)==(flag=='same-count'))
        for may in (False,True):
            ok = np.array(mask)&np.array([(r[0].year==2018)==may for r in rows])
            evaluate(flag+'-'+str(may),rows,pred,ok)
    for may in (False,True):
        test = np.array([(r[0].year==2018)==may for r in rows])
        print('changed',may,sum(abs(pred[test,2]-pred[test,4])>1e-8),sum(test))


def pooled_data(folder):
    import hashlib
    import xlrd
    remote_days = {'CETI22-027':date(2022,7,9)}
    for n,d in [(70,1),(86,2),(104,3),(109,4),(116,4),(157,7),(184,10),
                (192,10),(205,13),(221,13),(225,13),(232,15)]:
        remote_days[f'CETI23-{n:03d}'] = date(2023,3,d)
    merged = {key:sorted(s[1]+s[2]) for key,s in blocks.items()}
    files = []
    for line in (exp/'paired-opening.sha256').read_text().splitlines():
        if line.endswith('.xls'):
            sha,name = line.split()
            path = folder/name
            if hashlib.sha256(path.read_bytes()).hexdigest()!=sha:
                raise ValueError(f'Changed worksheet: {name}')
            files.append(path)
    if len(files)!=33:
        raise ValueError('Incomplete remote manifest')
    for path in files:
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        items = []
        for i in range(sheet.nrows):
            v = [float(t) for t in sheet.row_values(i) if t!='']
            if len(v)>=2:
                items.append(call(v[0],i+1,list(np.diff(v))))
        merged[remote_days.get(path.stem,date.max),path.stem,'',''] = sorted(items)
    counts = Counter()
    data = []
    for (d,tag,rec,part),events in sorted(merged.items()):
        kind = 'dev' if d.year<2018 else 'may' if d.year==2018 else 'unknown' if d==date.max else 'remote'
        for item in events:
            t = item.t
            j = bisect_left(events,(t,))
            prior = events[j-3:j]
            if j<3 or t-prior[0].t>30 or t-prior[-1].end<.1 or any(not r.summary or r.end>=t for r in prior):
                counts[kind,'history'] += 1
                continue
            if not item.summary:
                counts[kind,'target'] += 1
                continue
            a,b,c = [np.array(r.summary) for r in prior]
            x = [*c,*(t-r.t for r in prior),j-bisect_left(events,(t-10,)),t-prior[-1].end]
            mean = (a+b)/2
            features = np.r_[x,mean,abs(b-a),b-a,(b-a)*(c-mean)]
            data.append((d,tag,item.row,kind,features,item.summary[2],(a[2],b[2],c[2])))
            counts[kind,'kept'] += 1
    print('pooled-support',counts)
    return data


def transfer(rows):
    x = np.array([r[4] for r in rows])
    y = np.array([r[5] for r in rows])
    pred = np.empty((len(y),6))
    days = [r[0] for r in rows]
    for d in sorted(set(days)):
        tr = np.flatnonzero([s.year<2018 and abs((d-s).days)>1 for s in days])
        te = np.flatnonzero([s==d for s in days])
        freq = Counter(days[i] for i in tr)
        wt = np.array([1/freq[days[i]] for i in tr])
        for j,width in enumerate([8,14,17,20]):
            Z = x[:,:width]
            pred[te,j] = fit(Z[tr],y[tr],wt,Z[te])
            if j==2:
                rev = Z[te].copy()
                rev[:,14:] *= -1
                pred[te,4] = fit(Z[tr],y[tr],wt,rev)
        pred[te,5] = x[te,2]
        vals = abs(pred[te]-y[te,None])
        print('pooled-date',d,len(te),*vals.mean(0))
        for i in te:
            print('pooled',d if d!=date.max else 'undated',*rows[i][1:3],y[i],*pred[i])
    for kind in ['dev','may','remote','unknown']:
        mask = np.array([r[3]==kind for r in rows])
        ys = np.array([r[6] for r in rows])
        audit = np.column_stack([pred[:,1:3],ys.mean(1),np.median(ys,1)])
        evaluate('smooth-'+kind,rows,audit,mask)
        errors = abs(audit-y[:,None])
        print('equal-row',kind,*errors[mask].mean(0))
        if kind=='remote':
            for tag in sorted({r[1] for r in rows if r[3]==kind}):
                keep = mask & np.array([r[1]!=tag for r in rows])
                print('delete-file',tag,*errors[keep].mean(0))
                evaluate('omit-'+tag,rows,audit,keep)
        evaluate('pooled-'+kind,rows,pred,mask)
        means = np.array([abs(pred[ids]-y[ids,None]).mean(0) for d in sorted(set(days))
                          if (ids:=[j for j,r in enumerate(rows) if r[3]==kind and r[0]==d])])
        if len(means)>1:
            for h in (0,1,4,5):
                gain = means[:,h]-means[:,2]
                print('pool-gain',kind,h,sum(gain>0),np.min((sum(gain)-gain)/(len(gain)-1)))


main = build(.1)
predictions = forecast(main,'main')
forecast(main,'ids')
forecast(build(1.),'margin')

if len(sys.argv)>2:
    reuse(main,predictions)
    transfer(pooled_data(Path(sys.argv[2])))
