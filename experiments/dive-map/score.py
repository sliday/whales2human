"""Decode a depth profile after a dive and compare with a same-tag decoy."""
from itertools import product
from pathlib import Path
import json
import sys
import numpy as np
import pandas as pd
from scipy.io import loadmat
from social import audit

def dives(path):
    m=loadmat(path,squeeze_me=True,variable_names=['p','fs'])
    fs=float(m['fs'])
    p=m['p']
    z=p[np.floor(np.arange(int(len(p)/fs))*fs).astype(int)]
    edges=np.diff(np.r_[False,z>=20,False].astype(int))
    out=[]
    for a,b in zip(np.flatnonzero(edges==1),np.flatnonzero(edges==-1)):
        if a==0 or b==len(z) or b-a<300 or not np.isfinite(z[a-1:b+1]).all():
            continue
        if z[a:b].max()>=100:
            out.append((a,b,np.array([part.mean() for part in np.array_split(z[a:b],4)])))
    return out

def episodes(folder):
    d,_=audit(folder)
    data=[]
    coverage={}
    for tag,q in d.groupby('Tag'):
        file,=folder.glob(f'sw??_{tag[2:]}prh*.mat')
        runs=dives(file)
        coverage[tag]=[len(runs),0,0]
        for j,(a,b,profile) in enumerate(runs):
            end=min(b+900,runs[j+1][0] if j+1<len(runs) else np.inf)
            eligible=q[(q.TsTo>=b)&(q.TsTo<end)]
            if eligible.empty:
                continue
            r=eligible.sort_values(['TsTo','row']).iloc[0]
            coverage[tag][1]+=1
            coverage[tag][2]+=len(eligible)
            candidates=[(abs((f-e)-(b-a)),e,y) for e,f,y in runs if e!=a]
            decoy=min(candidates,key=lambda x:x[:2])[2] if candidates else np.full(4,np.nan)
            data.append(dict(tag=tag,day=tag[:-1],idn=r.IDN,truth=profile,decoy=decoy,
                context=[np.log1p(r.TsTo-b),r.depth_m,r.vertical_ms],
                move=[r.pitch_deg,r.roll_abs_deg,np.cos(r['now']),np.sin(r['now'])],
                sound=np.log([r.nClicks,r.ICI1,r.typical,r.Duration])))
    return pd.DataFrame(data),coverage

def fit(x,y,tr,te):
    if not len(tr):
        raise ValueError('empty training fold')
    train=x[tr]
    mu,sd=train.mean(0),train.std(0)
    z=(x-mu)/np.where(sd>1e-12,sd,1)
    center=y[tr].mean(0)
    slope=np.linalg.solve(z[tr].T@z[tr]+10*np.eye(x.shape[1]),z[tr].T@(y[tr]-center))
    return center+z[te]@slope

def evaluate(d):
    d=d.reset_index(drop=True)
    truth,decoy,context,move,sound=[np.stack(d[col]) for col in
                                  ('truth','decoy','context','move','sound')]
    body=np.column_stack([context,move])
    blocks=[g.index.to_numpy() for _,g in d.groupby('tag')]
    folds=[]
    for day,sub in d.groupby('day'):
        tr=d.index[~d.idn.isin(sub.idn)].to_numpy()
        te=sub.index.to_numpy()
        assert not np.intersect1d(tr,te).size
        folds.append((day,tr,te))
    def predict(x):
        out=np.zeros_like(truth)
        for day,tr,te in folds:
            out[te]=fit(x,truth,tr,te)
        return out
    def loss(pred,ref=truth):
        return abs(pred-ref).mean(axis=1)
    def by_day(y):
        return {day:np.mean([y[g.index].mean(axis=0) for _,g in d.loc[te].groupby('tag')],axis=0)
                for day,tr,te in folds}
    def avg(y):
        return np.mean(list(by_day(y).values()),axis=0)
    def choose(pred):
        diff=loss(pred,decoy)-loss(pred)
        good=np.isfinite(diff)
        hits=np.where(diff>0,1.0,np.where(diff==0,.5,0.0))
        out=d.loc[good,['day','tag']].copy()
        out['correct']=hits[good]
        return dict(n=int(good.sum()),hits=hits[good].sum(),
                    rate=out.groupby(['day','tag']).correct.mean().groupby(level=0).mean().mean())
    mean=predict(context[:,:0])
    simple=predict(context)
    movement=predict(body)
    full=predict(np.column_stack([body,sound]))
    errors=np.column_stack([loss(x) for x in (mean,simple,movement,full,full[:,::-1])])
    gains=[]
    for shifts in product(*(range(len(idx)) for idx in blocks)):
        rotated=sound.copy()
        for idx,offset in zip(blocks,shifts):
            rotated[idx]=np.roll(sound[idx],offset,axis=0)
        est=predict(np.column_stack([body,rotated]))
        gains.append(avg(loss(movement)-loss(est)))
    observed=gains[0]
    extreme=int((np.array(gains)>=observed-1e-9).sum())
    return dict(n=len(d),dates=len(folds),tags=len(blocks),ids=int(d.idn.nunique()),
                test_train={k:[len(te),len(tr)] for k,tr,te in folds},
                daily={k:v.tolist() for k,v in by_day(errors).items()},
                errors=avg(errors).tolist(),gain_m=observed,rotations=len(gains),
                extreme=extreme,p=extreme/len(gains),
                decoy_movement=choose(movement),decoy_full=choose(full))

if __name__=='__main__':
    d,c=episodes(Path(sys.argv[1]))
    biggest=d.groupby('day').size().idxmax()
    print(json.dumps(dict(coverage_order='complete dives, represented dives, eligible codas',
              coverage=c,error_order='mean, context, movement, full, reversed full',
              primary=evaluate(d),omitted=biggest,reduced=evaluate(d[d.day!=biggest])),
              indent=2,allow_nan=False))
