"""Cross-date fragmentation prediction from unmodified source metadata."""
from collections import Counter,defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np
from scipy.special import expit

HERE=Path(__file__).resolve().parent
DIGEST={'trains':'f4b9157ae8ef92ea8d8648e6f2d140e4404afef1535514aae50cf602ec96e533',
        'trains-planted':'cd19dbe289f51e85add963cefc6ff312d3a1b63a72646663aac87ae8ef0ebcf5'}
LEVELS=(12,15,18,22,26)


def date(name):
    return name.split('.')[1][:8]


def read(root,name):
    path=root/(name+'.csv')
    if sha256(path.read_bytes()).hexdigest()!=DIGEST[name]:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def save(name,rows):
    with (HERE/f'id-newdonor-{name}.csv').open('w') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def dataset(root):
    source={(r['file'],r['train']):r for r in read(root,'trains')}
    assert len(source)==8719
    plants=defaultdict(list)
    for r in read(root,'trains-planted'):
        plants[r['host']].append(r)
    for host,path in sorted(plants.items()):
        key,={(r['donor'],r['donor_train']) for r in path}
        src=source[key]
        assert tuple(int(r['level_db']) for r in path)==LEVELS
        attrs=dict(host=host,hostday=date(host),donor=key[0],day=date(key[0]),
                   train=key[1],device=src['recorder'])
        duration=float(src['end_s'])-float(src['start_s'])
        features=[np.log(float(src['clicks'])),np.log(duration),float(src['regular']),
                  np.log(float(src['interval_s'])),np.log1p(float(src['drift_deg'])),
                  np.log1p(float(src['click_error_deg']))]
        yield attrs,features,np.array([int(r['pieces'])>1 for r in path],dtype=float)


def fits(X,Y,w,columns):
    x=X[:,:columns].copy()
    keep=w>0
    w=w[keep]
    Y=Y[keep]
    center=np.average(x[keep,6:],axis=0,weights=w)
    sd=np.sqrt(np.average((x[keep,6:]-center)**2,axis=0,weights=w))
    assert np.all(sd>0)
    x[:,6:]=(x[:,6:]-center)/sd
    test=x
    x=x[keep]
    penalty=np.eye(columns)
    penalty[0,0]=0
    beta=np.zeros(columns)
    for _ in range(60):
        prob=expit(x@beta)
        grad=x.T@(w*(prob-Y))+penalty@beta
        if abs(grad).max()<1e-10:
            break
        beta-=np.linalg.solve(x.T@((w*prob*(1-prob))[:,None]*x)+penalty,grad)
    else:
        raise ArithmeticError('Newton did not converge')
    return expit(test@beta)


def run(data):
    design=np.array([[1,*[int(level==g) for g in LEVELS[1:]],int(a['device']=='BLE4'),*features]
                     for a,features,_ in data for level in LEVELS],dtype=float)
    y=np.concatenate([v for _,_,v in data])
    assert np.isfinite(design).all()
    dates=[{a['day'],a['hostday']} for a,_,_ in data]
    folds={}
    for i,(query,_,values) in enumerate(data):
        held=frozenset(dates[i])
        if held not in folds:
            train=[j for j,d in enumerate(dates) if d.isdisjoint(held)]
            counts=Counter(data[j][0]['donor'] for j in train)
            weight=np.zeros(len(data))
            for j in train:
                weight[j]=1/counts[data[j][0]['donor']]
            w=np.repeat(weight/5,5)
            assert np.isclose(sum(w),len(counts))
            folds[held]=train,[fits(design,y,w,n) for n in (8,12)]
        train,pred=folds[held]
        same=[data[j][0] for j in train if data[j][0]['device']==query['device']]
        observed={d for j in train for d in dates[j]}
        assert same and observed.isdisjoint(held)
        support=dict(training_hosts=len(train),training_files=len({data[j][0]['donor'] for j in train}),
                     device_files=len({r['donor'] for r in same}),device_days=len({r['day'] for r in same}),
                     shared_dates=len(observed&held))
        for q,level in enumerate(LEVELS):
            yield dict(**query,**support,level=level,multiple=int(values[q]),
                       baseline=pred[0][5*i+q],expanded=pred[1][5*i+q])


def balanced(rows,host=False):
    data=defaultdict(list)
    for r in rows:
        key=(r['hostday'],r['host']) if host else (r['day'],r['donor'],r['host'])
        data[key].append([(r[k]-r['multiple'])**2 for k in ('baseline','expanded')])
    for _ in range(2 if host else 3):
        above=defaultdict(list)
        for k,v in data.items():
            above[k[:-1]].append(np.mean(v,axis=0))
        data=above
    return np.mean(data[()],axis=0)


def summary(rows):
    for scope in ('all','equal_host_dates','device','level','day','donor','hostday',
                  'omit_day','omit_donor','omit_hostday'):
        k=scope.removeprefix('omit_')
        for label in sorted({r[k] for r in rows}) if k in rows[0] else ['all']:
            selected=[r for r in rows if label=='all' or (r[k]==label)!=scope.startswith('omit_')]
            b,x=balanced(selected,scope in ('equal_host_dates','hostday'))
            yield dict(scope=scope,label=label,hosts=len({r['host'] for r in selected}),
                       files=len({r['donor'] for r in selected}),days=len({r['day'] for r in selected}),
                       baseline=b,expanded=x,gain=b-x)


if __name__=='__main__':
    data=[row for row in dataset(Path(sys.argv[1])) if row[0]['device'] in ('BLE3','BLE4')]
    assert len(data)==141
    rows=list(run(data))
    save('predictions',rows)
    save('results',list(summary(rows)))
