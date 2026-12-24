"""Spacing overlap among concurrent track spans. No waveform or speaker inference."""
from collections import Counter,defaultdict
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import csv
import sys
import math
import numpy as np

HERE=Path(__file__).resolve().parent
REPS=9999
DIGEST={
    'spacing':'ce07f6fa73036da578b43906437c2d2b60a55311a9213961dda3d656daa58a05',
    'trains':'f4b9157ae8ef92ea8d8648e6f2d140e4404afef1535514aae50cf602ec96e533',
    'files':'7f1c1060241fc6d11641a21a96fafeb68595d27ec22ae1b1984b283da8686bf0'}


def read(root,name):
    f=root/(name+'.csv')
    if sha256(f.read_bytes()).hexdigest()!=DIGEST[name]:
        raise ValueError(f)
    with f.open() as stream:
        return list(csv.DictReader(stream))


def save(name,rows):
    with (HERE/f'id-angularcollision-{name}.csv').open('w') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def encounters(rows):
    sites=defaultdict(set)
    for r in rows:
        sites[r['recorder'][:3]].add(Path(r['path']).stem.split('.')[1][:8])
    lookup={}
    for site,days in sites.items():
        last=None
        for day in sorted(days):
            now=datetime.strptime(day,'%Y%m%d')
            if last is None or (now-last).days>2:
                start=day
            lookup[site,day]=site+'-'+start
            last=now
    return lookup


def groups(root):
    lookup=encounters(read(root,'files'))
    spacing=[r for r in read(root,'spacing') if r['train'] and r['spacing_ms']]
    index={(r['file'],r['train']):r for r in spacing}
    assert len(index)==len(spacing)==692
    files=defaultdict(list)
    for r in read(root,'trains'):
        s=index.get((r['file'],r['train']))
        if s is None or r['echo']!='no' or int(r['echo_minutes']):
            continue
        day=r['file'].split('.')[1][:8]
        az,el=map(math.radians,(float(r['azimuth_deg']),float(r['elevation_deg'])))
        spacing_us=Decimal(s['spacing_ms'])*1000
        assert int(spacing_us)==spacing_us
        files[r['file']].append(dict(train=int(r['train']),day=day,
            encounter=lookup[r['recorder'][:3],day],tilt=int(r['tilt_uncertain']),
            start=max(Decimal(r['start_s']),Decimal(s['start_s'])),
            end=min(Decimal(r['end_s']),Decimal(s['end_s'])),
            u=(math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el)),
            spacing=int(spacing_us)))
    return files


def angle(a,b):
    dot=sum(x*y for x,y in zip(a['u'],b['u']))
    return math.degrees(math.acos(max(-1,min(1,dot))))


def overlap(*rows):
    return min(r['end'] for r in rows)-max(r['start'] for r in rows)


def evaluate(root):
    rng=np.random.default_rng(1857)
    pairs,triples,null=[],[],[]
    for name,g in sorted(groups(root).items()):
        z=g[0]
        meta=dict(file=name,day=z['day'],encounter=z['encounter'],tilt=z['tilt'])
        near,far=defaultdict(list),defaultdict(list)
        for i,j in combinations(range(len(g)),2):
            a,b=g[i],g[j]
            span=overlap(a,b)
            if span<30:
                continue
            d=angle(a,b)
            label='near' if d<=15 else ('far' if d>=30 else 'middle')
            delta=abs(a['spacing']-b['spacing'])
            pairs.append(dict(**meta,a=a['train'],b=b['train'],degrees=d,bin=label,
                              seconds=span,delta_us=delta,collision=int(delta<=150)))
            if label!='middle':
                pool=near if label=='near' else far
                pool[i].append(j)
                pool[j].append(i)
        values=np.array([r['spacing'] for r in g])
        perm=rng.permuted(np.broadcast_to(values,(REPS,len(g))),axis=1)
        for i,a in enumerate(g):
            options=[(angle(a,g[j]),-angle(a,g[k]),g[j]['train'],g[k]['train'],j,k)
                     for j in near[i] for k in far[i] if overlap(a,g[j],g[k])>=30]
            if not options:
                continue
            dj,dk,tj,tk,j,k=min(options)
            dn,df=abs(values[i]-values[j]),abs(values[i]-values[k])
            triples.append(dict(**meta,focal=a['train'],near=tj,far=tk,seconds=overlap(a,g[j],g[k]),
                                near_deg=dj,far_deg=-dk,focal_us=values[i],
                                near_us=values[j],far_us=values[k],
                                near_match=int(dn<=150),far_match=int(df<=150)))
            null.append((abs(perm[:,i]-perm[:,j])<=150).astype(int)-
                        (abs(perm[:,i]-perm[:,k])<=150).astype(int))
    return pairs,triples,np.array(null)


def balance(p):
    data=defaultdict(list)
    for r,value in p:
        data[r['encounter'],r['day'],r['file']].append(value)
    for _ in range(3):
        above=defaultdict(list)
        for k,v in data.items():
            above[k[:-1]].append(np.mean(v,axis=0))
        data=above
    return np.mean(data[()],axis=0)


def summary(rows,null):
    support=Counter(r['encounter'] for r in rows)
    for scope in ('all','at_least_five','stable_tilt','day','encounter','omit'):
        field='day' if scope=='day' else 'encounter'
        keys=sorted({r[field] for r in rows}) if scope in ('day','encounter','omit') else ['all']
        for target in keys:
            indices=[i for i,r in enumerate(rows)
                     if (target=='all' or (r[field]==target)!=(scope=='omit'))
                     and (scope!='stable_tilt' or not r['tilt'])
                     and (scope!='at_least_five' or support[r['encounter']]>=5)]
            p=[rows[i] for i in indices]
            n,f=balance([(r,[r['near_match'],r['far_match']]) for r in p])
            draws=balance([(rows[i],null[i]) for i in indices])
            yield dict(scope=scope,target=target,queries=len(p),files=len({r['file'] for r in p}),
                       days=len({r['day'] for r in p}),encounters=len({r['encounter'] for r in p}),
                       near=sum(r['near_match'] for r in p),far=sum(r['far_match'] for r in p),
                       both=sum(r['near_match']*r['far_match'] for r in p),
                       near_balanced=n,far_balanced=f,difference=n-f,
                       null_mean=draws.mean(),null95=np.quantile(draws,.95),
                       tail=(1+sum(draws>=n-f-1e-12))/(REPS+1))


if __name__=='__main__':
    pairs,triples,null=evaluate(Path(sys.argv[1]))
    save('pairs',pairs)
    save('triples',triples)
    save('results',list(summary(triples,null)))
    out=[]
    for category in ('near','middle','far'):
        p=[r for r in pairs if r['bin']==category]
        out.append(dict(bin=category,pairs=len(p),matches=sum(r['collision'] for r in p),
                        files=len({r['file'] for r in p}),days=len({r['day'] for r in p}),
                        encounters=len({r['encounter'] for r in p}),
                        balanced=balance([(r,r['collision']) for r in p])))
    save('pair-rates',out)
