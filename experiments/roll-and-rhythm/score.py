"""Does roll modify the predictive value of the four timing features?"""
import json
from pathlib import Path
import sys
import numpy as np
from scipy.io import loadmat
from social import audit, pose

def sample(folder):
    d,_=audit(folder)
    d=d[(d.guy_coda_type=='1+1+3') & (d.nClicks==5) & (d.Duration<8)].copy()
    for tag,q in d.groupby('Tag'):
        file,=folder.glob(f'sw??_{tag[2:]}prh*.mat')
        m=loadmat(file,squeeze_me=True,variable_names=['fs','p','pitch','roll','head'])
        for i,t in q.TsTo.items():
            a,b=np.floor(np.array([t-1,t])*m['fs']).astype(int)
            d.at[i,'side']=np.degrees(np.median(m['roll'][a:b]))
            d.at[i,'end']=pose(m,t,8,10)
    flow=dict(typed=len(d),follow=int(d.end.notna().sum()))
    d=d[d.end.notna() & d.side.abs().between(10,90)].copy()
    d['sign']=np.sign(d.side)
    d['y']=(np.degrees(d.end-d['now'])+180)%360-180
    return d.sort_values(['Tag','TsTo'],kind='stable').reset_index(drop=True),flow

def ridge(x,y,train,test):
    # Batch over the observed array and its rotations.
    t=x[:,train,:]
    mu=t.mean(axis=1,keepdims=True)
    sd=t.std(axis=1,keepdims=True)
    sd=np.where(sd>1e-12,sd,1)
    z=(t-mu)/sd
    a=z.transpose(0,2,1)
    mean=y[train].mean()
    w=np.linalg.solve(a@z+10*np.eye(x.shape[-1]),a@(y[train,None]-mean))
    return np.clip((((x[:,test,:]-mu)/sd)@w)[:,:,0]+mean,-180,180)

def evaluate(d,reps=0):
    d=d.reset_index(drop=True)
    y=d.y.to_numpy()
    base=d[['side','sign','heading_change_deg','depth_m','vertical_ms','pitch_deg']].to_numpy()
    base=np.column_stack([base,abs(d.side)])
    ix=np.arange(len(d))
    ids=np.tile(ix,(reps+1,1))
    rng=np.random.default_rng(2101)
    for _,q in d.groupby(['Tag','sign']):
        k=q.index.to_numpy()
        shifts=rng.integers(len(k),size=reps)
        ids[1:,k]=k[(np.arange(len(k))-shifts[:,None])%len(k)]
    gaps=d[['ICI1','ICI2','ICI3','ICI4']].to_numpy()
    timing=np.log(np.column_stack([gaps[:,:3]/gaps[:,3:],d.Duration]))[ids]
    additive=np.concatenate([np.broadcast_to(base,(len(ids),*base.shape)),timing],axis=2)
    mirror=np.concatenate([additive,timing*d.sign.to_numpy()[None,:,None]],axis=2)
    blocks=[]
    daily={}
    for day,sub in d.groupby('group'):
        train=~d.IDN.isin(sub.IDN).to_numpy()
        test=sub.index.to_numpy()
        assert train.sum()>0 and not train[test].any()
        def error(pred):
            err=abs((pred-y[test]+180)%360-180)
            return np.mean([err[:,(sub.Tag==tag).to_numpy()].mean(1)
                            for tag in sub.Tag.unique()],axis=0)
        obs=[error(np.zeros((1,len(test))))[0],
             error(ridge(base[None,:,:],y,train,test))[0]]
        e0=error(ridge(additive,y,train,test))
        e1=error(ridge(mirror,y,train,test))
        blocks.append(e0-e1)
        daily[day]=[len(sub),*obs,e0[0],e1[0]]
    gains=np.array(blocks)
    dif=gains.mean(axis=0)
    out=dict(n=len(d),tags=int(d.Tag.nunique()),wearers=int(d.IDN.nunique()),
             dates=len(daily),mean_deg=np.mean(list(daily.values()),axis=0)[1:].tolist(),
             gain=dif[0],wins=int(sum(gains[:,0]>0)),daily=daily)
    if reps:
        extreme=int((dif[1:]>=dif[0]-1e-10).sum())
        out.update(extreme=extreme,p=(1+extreme)/(1+reps),
                   null95=np.quantile(dif[1:],[.025,.975]).tolist())
    return out

if __name__=='__main__':
    d,flow=sample(Path(sys.argv[1]))
    big=d.group.value_counts().idxmax()
    both=d[d.groupby('Tag').sign.transform('nunique')==2]
    print(json.dumps(dict(flow=flow,by_sign=d.sign.value_counts().to_dict(),
                          order='n (daily only), no turn, movement, additive, interaction',
                          primary=evaluate(d,1999),omitted=big,
                          reduced=evaluate(d[d.group!=big]),both_signs=evaluate(both)),
                     indent=2,allow_nan=False))
