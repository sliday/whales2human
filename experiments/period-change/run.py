"""Changes in one marked stream as predictors of the next three periods."""
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path
from runpy import run_path
from math import log
import sys
import numpy as np

root = Path(sys.argv[1])
exp = Path(__file__).resolve().parents[1]
load = run_path(str(exp/'half-second/sections.py'))
meta = load['rows'](root/'roles.csv','17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
original = load['rows'](root/'dialogues.csv','1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2')
sections = load['crosswalk'](meta,original)
blocks = defaultdict(lambda: defaultdict(list))
for i,r in meta.items():
    tag = r['Tag']
    dt = datetime.strptime(r['Date'].replace('מרץ','03').replace('מאי','05'),'%d-%m-%Y').date()
    name = tag+'_'+r['REC']+'_'+str(sections.get(i,''))
    blocks[dt,name][int(r['Whale'])].append((float(r['TsTo']),i))
for sheet in run_path(str(exp/'may_wearer_join.py'))['load_s04'](root):
    if any(r['focal'] not in (0,1) for r in sheet['rows']):
        print('skip',sheet['stem'])
        continue
    for r in sheet['rows']:
        if r['times']:
            k = date.fromisoformat(sheet['date']),sheet['stem']
            blocks[k][2-int(r['focal'])].append((float(min(r['times'])),r['line']))


def windows(k,role,mode):
    streams = blocks[k]
    if mode=='two' and set(streams)!={1,2}:
        return []
    own = sorted(streams.get(role,[]))
    other = sorted(streams.get(3-role,[]))
    need = 1 if mode=='all' else 3
    rows = []
    for j,(t,i) in enumerate(own):
        before = [s for s,_ in other if s<t]
        if j<2 or len(before)<3 or t-before[-1]>10 or (mode=='age' and t-before[-1]<1):
            continue
        history = list(np.diff([s for s,_ in own[j-2:j+1]]))+list(np.diff(before[-3:]))
        if min(history)<1 or max(history)>15:
            continue
        x0,x,z0,z = map(log,history)
        y = np.diff([s for s,_ in own[j:j+need+1]])
        ok = len(y)==need and min(y)>=1 and max(y)<=15
        if mode=='main':
            risk[k[0].year==2018,role,int(np.sign(z-z0)),bool(ok)] += 1
        if ok:
            rows.append((i,[1,x0,x,z,t-before[-1],z-z0],[log(v)-x for v in y]))
    if len(rows)<2:
        return []
    return [(*k,i,f+[rows[h-1][1][-1]],y) for h,(i,f,y) in enumerate(rows)]


def score(label,rows,balanced=False):
    if not rows:
        print('empty',label)
        return {}
    days = [r[0] for r in rows]
    X = np.array([r[3] for r in rows])
    Y = np.array([r[4] for r in rows])
    results = {}
    for dt in sorted(set(days)):
        train = np.array([d.year<2018 and abs((dt-d).days)>1 for d in days])
        test = np.where([d==dt for d in days])[0]
        freq = Counter(d for d in days if d.year<2018)
        wt = np.sqrt([1/freq[d] for d,use in zip(days,train) if use])
        predictions = []
        for cols in [list(range(5)),list(range(6)),[0,1,2,3,4,6]]:
            Z = X[:,cols]
            beta = np.linalg.lstsq(Z[train]*wt[:,None],Y[train]*wt[:,None],rcond=None)[0]
            predictions.append(Z[test]@beta)
            if cols[-1]==5:
                slope = beta[-1]
        predictions.append(np.zeros_like(Y[test]))
        P = np.stack(predictions,axis=2)
        loss = (P-Y[test,:,None])**2
        names = np.array([rows[i][1] for i in test])
        mean = np.mean([loss[names==n].mean(0) for n in sorted(set(names))],0) if balanced else loss.mean(0)
        results[dt] = mean
        for h,m in enumerate(mean):
            print('day',label,dt,h+1,len(test),len(set(names)),*m,slope[h])
        if label=='main':
            for sign in [-1,1]:
                keep = np.sign(X[test,5])==sign
                if keep.any():
                    print('sign',dt,sign,sum(keep),*loss[keep,0,:2].mean(0))
        for j,i in enumerate(test):
            print('row',label,dt,rows[i][1],rows[i][2],*X[i],*Y[i],*P[j].flatten())
    for may in [False,True]:
        subset = [v for d,v in results.items() if (d.year==2018)==may]
        if not subset:
            print('missing',label,may)
            continue
        arr = np.array(subset)
        delta = arr[:,:,0]-arr[:,:,1]
        for h,m in enumerate(arr.mean(0)):
            v = delta[:,h]
            loo = (v.sum()-v)/max(len(v)-1,1)
            print('score',label,may,h+1,len(v),*m,sum(v>0),min(loo),max(loo))
    return results


risk = Counter()
main = {k:windows(k,1,'main') for k in sorted(blocks)}
print('support',sorted(risk.items()))
score('main',[r for v in main.values() for r in v])
for mode in ['two','age','all']:
    score(mode,[r for k in sorted(blocks) for r in windows(k,1,mode)])
back = {k:windows(k,2,'back') for k in sorted(blocks) if main[k]}
both = [k for k in back if back[k]]
fwd = score('wearer',[r for k in both for r in main[k]],True)
rev = score('other',[r for k in both for r in back[k]],True)
for d in fwd:
    print('direction',d,*(1-v[d][0,1]/v[d][0,0] for v in (fwd,rev)))

for may in [False,True]:
    diffs = [rev[d][0,1]/rev[d][0,0]-fwd[d][0,1]/fwd[d][0,0]
             for d in fwd if (d.year==2018)==may]
    if len(diffs)>1:
        delete = (sum(diffs)-np.array(diffs))/(len(diffs)-1)
        print('contrast',may,np.mean(diffs),min(delete),max(delete))
    for sign in [-1,1]:
        for col in [5,6]:
            groups = defaultdict(list)
            for group in main.values():
                for d,name,i,x,y in group:
                    if (d.year==2018)==may and np.sign(x[col])==sign:
                        groups[d].append(int(np.sign(y[0])==sign))
            print('agree',may,sign,col,sum(map(sum,groups.values())),sum(map(len,groups.values())),
                  len(groups),np.mean([np.mean(v) for v in groups.values()]))
