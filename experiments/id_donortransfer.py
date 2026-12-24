"""Held-background fragmentation probabilities on #1857's five-level table."""
from collections import defaultdict
from pathlib import Path
from hashlib import sha256
import csv
import sys
import numpy as np

HERE=Path(__file__).resolve().parent
DIGEST='cd19dbe289f51e85add963cefc6ff312d3a1b63a72646663aac87ae8ef0ebcf5'
LEVELS=(12,15,18,22,26)
METHODS=('recorder_mean','neighbors','own','mixed')
REPS=4999


def date(name):
    return name.split('.')[1][:8]


def recorder(name):
    return name.split('.')[0]


def save(name,rows):
    with (HERE/f'id-donortransfer-{name}.csv').open('w') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def cases(source):
    if sha256(source.read_bytes()).hexdigest()!=DIGEST:
        raise ValueError(source)
    raw=defaultdict(list)
    with source.open() as f:
        for r in csv.DictReader(f):
            raw[r['host']].append(r)
    for host,path in sorted(raw.items()):
        assert tuple(int(r['level_db']) for r in path)==LEVELS
        key,={(r['donor'],r['donor_train'],int(r['laid'])) for r in path}
        assert recorder(key[0])==recorder(host)
        yield host,key,np.array([int(r['pieces']) for r in path])


def train(data,fold,rng):
    unit,held,source=fold
    grouped=defaultdict(lambda:defaultdict(list))
    for h,k,p in data:
        if recorder(h)!=unit or date(h) in (held,source) or date(k[0])==held:
            continue
        grouped[k][date(h)].append(p>1)
    templates=sorted(grouped,key=lambda k:(k[2],k))
    rates={k:np.mean([np.mean(v,axis=0) for v in grouped[k].values()],axis=0)
           for k in templates}
    perm={}
    if len(templates)>=5:
        groups=len(templates)//5
        for g in range(groups):
            members=templates[5*g:5*(g+1) if g+1<groups else None]
            values=np.array([rates[q] for q in members])
            order=rng.permuted(np.broadcast_to(np.arange(len(members)),(REPS,len(members))),axis=1)
            for i,k in enumerate(members):
                perm[k]=values[order[:,i]]
    return grouped,rates,perm


def evaluate(data):
    folds={}
    rng=np.random.default_rng(1857)
    for h,k,p in data:
        fold=recorder(h),date(h),date(k[0])
        if fold not in folds:
            folds[fold]=train(data,fold,rng)
        hist,rates,perm=folds[fold]
        if k not in rates:
            continue
        assert len(rates)>=10
        others=sorted((j for j in rates if j[0]!=k[0]),
                      key=lambda j:(abs(np.log(j[2]/k[2])),j))
        assert len(others)>=5
        rec=np.mean([rates[j] for j in others],axis=0)
        near=np.mean([rates[j] for j in others[:5]],axis=0)
        own=rates[k]
        pred=np.stack((rec,near,own,(near+own)/2))
        info=dict(host=h,day=fold[1],recorder=fold[0],donor=k[0],train=k[1],laid=k[2],
                  history_dates=len(hist[k]),history_hosts=sum(map(len,hist[k].values())),
                  available=len(rates),other=len(others),
                  nearest_ratio=max(others[0][2]/k[2],k[2]/others[0][2]),
                  fifth_ratio=max(others[4][2]/k[2],k[2]/others[4][2]))
        y=p>1
        losses=(pred-y)**2
        null=(((near+perm[k])/2-y)**2).mean(1)
        yield info,p,pred,losses,null


def balanced(rows,template=False):
    groups=defaultdict(list)
    for r,p,_,loss,null in rows:
        key=(r['donor'],r['train'],r['laid']) if template else r['day']
        groups[key].append(np.r_[loss.mean(1),null])
    return np.mean([np.mean(v,axis=0) for v in groups.values()],axis=0)


def summary(rows):
    for name in ('all','template','recorder','day','donor'):
        keys=sorted({r[0][name] for r in rows}) if name not in ('all','template') else ['all']
        for k in keys:
            if name in ('all','template'):
                selected=rows
            else:
                selected=[r for r in rows if (r[0][name]==k)==(name=='recorder')]
            out=dict(scope=name,value=k,hosts=len(selected),days=len({r[0]['day'] for r in selected}))
            result=balanced(selected,name=='template')
            out.update(zip(METHODS,result[:4]))
            out.update(null_mean=result[4:].mean(),null05=np.quantile(result[4:],.05),
                       tail=(1+sum(result[4:]<=result[3]+1e-12))/(REPS+1))
            yield out


if __name__=='__main__':
    data=list(cases(Path(sys.argv[1])))
    rows=list(evaluate(data))
    assert len(rows)==81
    save('predictions',[dict(**r,level=db,pieces=p[i],**dict(zip(METHODS,v[:,i])))
                        for r,p,v,_,_ in rows for i,db in enumerate(LEVELS)])
    save('results',list(summary(rows)))
    daily=defaultdict(list)
    for r,p,v,loss,null in rows:
        daily[r['day']].append(loss)
    avg=np.mean([np.mean(v,axis=0) for v in daily.values()],axis=0)
    save('levels',[dict(level=db,positive=sum(int(row[1][i]>1) for row in rows),
                        **dict(zip(METHODS,avg[:,i]))) for i,db in enumerate(LEVELS)])
