"""A matched next mark and continuation of the initiator's turn."""
import json
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.io import loadmat
from social import audit,pose,checked_csv,RETAG,CONTEXT

def delta(to,old):
    return (np.rad2deg(to-old)+180)%360-180

def gaps(r):
    return np.array([r[f'ICI{k}'] for k in range(1,int(r.nClicks))])

def sample(path):
    d,_=audit(path)
    a=checked_csv(path/'retagged.csv',RETAG).join(checked_csv(path/'retag_context.csv',CONTEXT))
    original=a.sort_values(['Tag','REC','TsTo','row'])
    q=original.groupby(['Tag','REC']).shift(-1).loc[d.index]
    delay=q.TsTo-d.TsTo-d.Duration
    eligible=(q.Focal==0)&(q.motion=='ok')&(q.view_risk==0)&(q.dual_credit==0)
    eligible &= (q.nClicks>=3)&delay.between(0,5)
    flow=dict(exchanges=int(eligible.sum()))
    d=d[eligible & d.future.notna()]
    flow['future']=len(d)
    events=[]
    for tag,sub in d.groupby('Tag'):
        file,=path.glob(f'sw??_{tag[2:]}prh*.mat')
        m=loadmat(file,squeeze_me=True,variable_names=['fs','p','pitch','head'])
        for i,r in sub.iterrows():
            s=q.loc[i]
            x,y=gaps(r),gaps(s)
            h=pose(m,s.TsTo,-1,0)
            if not (np.isfinite(h) and (y>0).all() and abs(y.sum()-s.Duration)<=.005
                    and s.TsTo+s.Duration<r.TsTo+20):
                continue
            sign=np.sign(r.heading_change_deg)
            match=len(x)==len(y) and abs(x/x.sum()-y/y.sum()).sum()<=.2
            events.append(dict(tag=tag,date=tag[:-1],t=r.TsTo,angle=abs(r.heading_change_deg),
                prior=sign*delta(h,r['now']),depth=r.depth_m,speed=r.vertical_ms,
                nx=np.log(r.nClicks),ny=np.log(s.nClicks),delay=delay[i],
                match=int(match),continued=int(sign*delta(r.future,h)>0)))
    a=pd.DataFrame(events).sort_values(['tag','t'],kind='stable')
    flow['valid']=len(a)
    a=a[a.angle.between(3,90)]
    flow.update(turning=len(a),turning_matches=int(a.match.sum()),
                before_pairing={k:[len(x),int(x.match.sum())] for k,x in a.groupby('tag')})
    return a[a.groupby('tag').match.transform('nunique')==2].reset_index(drop=True),flow

def estimate(a,draws=0):
    a=a.reset_index(drop=True)
    tag_dummies=pd.get_dummies(a.tag,dtype=float).to_numpy()
    x=np.column_stack([tag_dummies,a[['angle','prior','depth','speed','nx','ny','delay']]])
    w=1/(a.groupby('date').tag.transform('nunique')*a.groupby('tag').tag.transform('size'))
    sw=np.sqrt(w.to_numpy())[:,None]
    design=x*sw
    full=np.column_stack([design,a.match.to_numpy()*sw[:,0]])
    if np.linalg.matrix_rank(full)<full.shape[1]:
        return dict(n=len(a),adjusted=None)
    # Weighted residualization is algebraically equivalent to refitting.
    rotations=np.tile(a.match.to_numpy()[:,None],(1,1+draws))
    rng=np.random.default_rng(2201)
    for _,q in a.groupby('tag'):
        idx=q.index.to_numpy()
        shifts=rng.integers(len(q),size=draws)
        rotations[idx,1:]=q.match.to_numpy()[(np.arange(len(q))[:,None]-shifts)%len(q)]
    y=a.continued.to_numpy()[:,None]*sw
    z=rotations*sw
    z-=design@np.linalg.lstsq(design,z,rcond=None)[0]
    den=(z*z).sum(axis=0)
    assert (den>1e-14).all()
    beta=(y*z).sum(axis=0)/den
    res=dict(n=len(a),adjusted=beta[0])
    if draws:
        b=int((beta[1:]>=beta[0]-1e-10).sum())
        res.update(extreme=b,p=(b+1)/(draws+1),
                   null95=np.quantile(beta[1:],[.025,.975]).tolist())
    return res

def report(a,flow):
    if not len(a):
        return dict(flow=flow,paired=0)
    bytag={}
    for tag,b in a.groupby('tag'):
        bytag[tag]=[[int(v.continued.sum()),len(v)] for _,v in b.groupby('match')]
    means=a.groupby(['date','tag','match']).continued.mean().unstack()
    dates=means.groupby(level=0).mean()
    # Post-score: remove count differences and look at overlap.
    five=a[(a.nx==np.log(5)) & (a.ny==np.log(5))]
    fixed={tag:[[int(g.continued.sum()),len(g)] for _,g in sub.groupby('match')]
           for tag,sub in five.groupby('tag') if sub.match.nunique()==2}
    spaced={}
    for tag,q in a.groupby('tag'):
        keep=[]
        for t in q.t:
            if not keep or t-keep[-1]>=31:
                keep.append(t)
        spaced[tag]=len(keep)
    return dict(flow=flow,post_score_five_five=fixed,five_n=len(five),
                nonoverlap_31s=spaced,primary=estimate(a,4999),by_tag_mismatch_then_match=bytag,
                daily_difference=(dates[1]-dates[0]).to_dict(),
                rates_mismatch_match=dates.mean().tolist(),raw_gain=(dates[1]-dates[0]).mean(),
                omit={k:estimate(a[a.date!=k]) for k in dates.index if len(dates)>1})

if __name__=='__main__':
    print(json.dumps(report(*sample(Path(sys.argv[1]))),indent=2,allow_nan=False))
