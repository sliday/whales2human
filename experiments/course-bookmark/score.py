"""Return to one's own heading. Outcomes are read after matching."""
from itertools import product
import json
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.io import loadmat
from social import audit, pose, RELEASE, checked_csv, RETAG, linked_dates

def angle(x,y):
    return abs(np.degrees(np.angle(np.exp(1j*(x-y)))))

def feasible(m,tag,t):
    if t+120>=RELEASE.get(tag,np.inf):
        return None
    h=pose(m,t,-1,1)
    past=pose(m,t,-6,-1)
    if not np.isfinite([h,past]).all():
        return None
    diffs=[angle(h,pose(m,t,k,k+5)) for k in range(10,51,10)]
    turn=max((x for x in diffs if np.isfinite(x)),default=0.)
    if turn<45 or not np.isfinite(pose(m,t,110,120)):
        return None
    i,j=np.floor((t+np.array([-1,1]))*m['fs']).astype(int)
    return np.array([np.median(m['p'][i:j]),turn,angle(h,past),t])

def pairs(folder):
    d,_=audit(folder)
    calls=checked_csv(folder/'retagged.csv',RETAG)
    cap=np.array([30,30,45,1800])
    rows=[]
    counts={}
    for tag,q in d.groupby('Tag'):
        file,=folder.glob(f'sw??_{tag[2:]}prh*.mat')
        m=loadmat(file,squeeze_me=True,variable_names=['fs','p','pitch','head'])
        marked=calls.loc[calls.Tag==tag,'TsTo'].to_numpy()
        obs=[a for t in sorted(q.TsTo) if (a:=feasible(m,tag,t)) is not None]
        times=sorted(set(int(k) for x in obs for k in
                     range(10*max(1,int(np.ceil((x[-1]-1800)/10))),
                           int(np.floor(x[-1]+1800))+1,10)))
        controls={t:c for t in times if np.min(abs(marked-t))>=10
                  and (c:=feasible(m,tag,t)) is not None}
        counts[tag]=[len(q),len(obs),len(controls),0]
        used=[]
        for x in obs:
            choices=[]
            for t,y in controls.items():
                diff=abs(y-x)
                if diff[-1]>=130 and (diff<=cap).all():
                    choices.append((np.sum(diff/cap),t))
            if not choices:
                continue
            _,key=min(choices)
            y=controls.pop(key)
            counts[tag][-1]+=1
            keep=all(abs(t-u)>=130 for t in (x[-1],key) for u in used)
            if keep:
                used.extend([x[-1],key])
            def outcome(t):
                return angle(pose(m,t,-1,1),pose(m,t,110,120))
            rows.append(dict(tag=tag,group=tag[:-1],IDN=q.IDN.iloc[0],
                         focal=outcome(x[-1]),control=outcome(key),keep=keep))
    return counts,pd.DataFrame(rows)

def flip(v,g):
    stats=[np.mean(v*np.asarray(signs)[g])
           for signs in product([-1,1],repeat=int(g.max())+1)]
    return dict(possible=len(stats),p=float(np.mean(stats>=np.mean(v)-1e-12)))

def summarize(d):
    if not len(d):
        return dict(n=0)
    d=d.copy()
    d['f']=(d.focal<=15).astype(int)
    d['c']=(d.control<=15).astype(int)
    x=d.groupby(['group','tag'])[['f','c','focal','control']].mean().groupby(level=0).mean()
    gains=(x.f-x.c).to_numpy()
    return dict(n=len(d),tags=int(d.tag.nunique()),wearers=int(d.IDN.nunique()),
                dates=len(x),raw=[int(d.f.sum()),int(d.c.sum())],
                equal_date=x.mean().to_dict(),gain=gains.mean(),
                daily={day:[int((d.group==day).sum()),*row] for day,row in zip(x.index,x.values)},
                date_flip=flip(gains,np.arange(len(gains))),
                linked_flip=flip(gains,linked_dates(d,x.index.to_numpy())),
                omit={k:float(np.delete(gains,j).mean())
                      for j,k in enumerate(x.index) if len(x)>1})

if __name__=='__main__':
    counts,d=pairs(Path(sys.argv[1]))
    print(json.dumps(dict(flow_order='parent, eligible, controls, pairs',
                     by_tag=counts,daily_order='pairs, focal rate, control rate, focal deg, control deg',
                     main=summarize(d),spaced=summarize(d[d.keep]) if len(d) else None),
                     allow_nan=False,indent=2))
