"""Anonymous partition agreement on two channels of the same sw061b tag."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import runpy
import sys

import numpy as np
import soundfile as sf

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
m = runpy.run_path(str(here/'stereo_caller_label.py'))
fs = m['FS']
assert fs == 120000


def candidates():
    m['verify'](root)
    rows = m['load_rows'](root/m['S19A_NAME'])
    m['clusters'](rows)
    joined = sorted(m['join_clips'](rows),key=lambda p:(p[1]['start'],p[0]))
    clock = np.concatenate([r['t'] for r in rows])
    last = -np.inf
    comp = {}
    for i,r in joined:
        if r['start']-.5>last:
            parent = i
        comp[i] = parent
        last = max(last,r['start']+r['duration']+.5)
    stages = Counter()
    seen = set()
    for (i,a),(j,b) in combinations(joined,2):
        if a['rec']!=b['rec'] or not a['complete'] or not b['complete'] or a['end']<=b['start']:
            continue
        stages['pair'] += 1
        seq = [[v for v in r['t'] if np.count_nonzero(abs(clock-v)<=.010)==1] for r in (a,b)]
        if min(map(len,seq))<4:
            continue
        stages['isolated'] += 1
        t = np.array([v for s in seq for v in s[:2]+s[-2:]])
        for k,r in sorted([(i,a),(j,b)]):
            frames = np.rint((t-r['start']+.5)*fs).astype(int)
            path = root/'S07'/f'{k}.wav'
            if frames.min()>=3840 and frames.max()+960<=sf.info(path).frames:
                break
        else:
            continue
        stages['covered'] += 1
        assert comp[i]==comp[j] and a['cluster']==b['cluster']
        if comp[i] in seen:
            continue
        seen.add(comp[i])
        stages['disjoint'] += 1
        order = frames.argsort()
        f = frames[order]
        assert min(np.diff(f))>=1200
        meta = dict(clip=k,component=comp[i],cluster=a['cluster'],line1=a['line'],line2=b['line'],
                    frames=' '.join(map(str,f)),truth=mask(order<4),roles=''.join([a['role'],b['role']]))
        x,rate = sf.read(path,always_2d=True)
        assert rate==fs and x.shape[1]==2 and np.isfinite(x).all()
        idx = f[:,None]+np.arange(-240,960)
        meta['rho'] = float(np.corrcoef(x.T)[0,1])
        meta['copy'] = int(np.array_equal(x[:,0],x[:,1]))
        yield meta,x[idx].transpose(2,0,1),x[idx-3600].transpose(2,0,1)
    print('Timing',dict(stages))


def mask(bits):
    return ''.join('A' if x==bits[0] else 'B' for x in bits)


def screen():
    data = list(candidates())
    owners = defaultdict(list)
    for info,cuts,_ in data:
        info['constant'] = int(np.any(np.ptp(cuts,axis=2)==0))
        info['clipped'] = int(abs(cuts).max()>=.999)
        info['repeated'] = 0
        for cut in cuts.reshape(-1,1200):
            owners[sha256(cut.tobytes()).digest()].append(info['clip'])
    dup = {k for ids in owners.values() if len(ids)>1 for k in ids}
    for info,_,_ in data:
        info['repeated'] = int(info['clip'] in dup)
    save('support',[info for info,_,_ in data])
    print('Exclusions',[(k,sum(info[k] for info,_,_ in data))
                        for k in ('copy','constant','clipped','repeated')])
    kept = [(info,z,bg) for info,z,bg in data
            if not any(info[k] for k in ('copy','constant','clipped','repeated'))]
    print('Retained',len(kept),Counter(info['roles'] for info,_,_ in kept),
          'absolute rho',np.quantile([abs(r['rho']) for r,_,_ in kept],[0,.5,1]))
    return kept


def save(name,rows):
    with (here/f'id-partitiontag-{name}.csv').open('w') as f:
        out = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


splits = np.array([(True,)+bits for bits in product((False,True),repeat=7) if not all(bits)])


def feature(z,key):
    x = z-z.mean(1,keepdims=True)
    if key=='level':
        return np.log(np.sqrt((x*x).mean(1,keepdims=True)))
    mag = abs(np.fft.rfft(x*np.hanning(x.shape[1]),axis=1))[:,30:201]
    n = np.linalg.norm(mag,axis=1,keepdims=True)
    return mag/np.where(n>0,n,1)


def choose(x,balanced):
    s = splits[splits.sum(1)==4] if balanced else splits
    d = np.sum((x[:,None]-x[None,:])**2,axis=2)
    costs = sum(((g@d)*g).sum(1)/(2*g.sum(1)) for g in (s,~s))
    best = s[costs<=costs.min()+1e-10]
    # Verify both search order and centroid arithmetic independently.
    def loss(a):
        return ((a-a.mean(0))**2).sum()
    direct = [loss(x[g])+loss(x[~g]) for g in s[:,::-1]]
    assert {mask(g) for g in best}=={mask(g) for g,c in zip(s[:,::-1],direct) if c<=min(direct)+1e-10}
    return mask(best[0]) if len(best)==1 else '-'


def status(u,v,y):
    if '-' in (u,v):
        return 'unresolved'
    if u==v:
        return 'both' if u==y else 'same_wrong'
    if y in (u,v):
        return 'first' if u==y else 'second'
    return 'different_wrong'


def summarize(rows):
    clusters = sorted({r['cluster'] for r in rows})
    print('support',len(rows)//6,clusters)
    if not clusters:
        return
    for balanced in (False,True):
        means = []
        print('splits',35 if balanced else 127)
        for key in ('spectrum','level','background'):
            sub = [r for r in rows if r['method']==key and r['balanced']==balanced]
            pooled = Counter(r['status'] for r in sub)
            rates = []
            for cid in clusters:
                count = Counter(r['status'] for r in sub if r['cluster']==cid)
                rates.append(count['both']/sum(count.values()))
                print(key,cid,dict(count))
            print(key,'pooled',dict(pooled),'mean',round(np.mean(rates),6),
                  'both / agreements',pooled['both'],pooled['both']+pooled['same_wrong'])
            means.append(rates)
        deltas = np.array(means[0])-np.array(means[1:])
        if len(clusters)>1:
            print('omit gains vs level then background',
                  np.round((deltas.sum(1,keepdims=True)-deltas)/(len(clusters)-1),5))


if __name__ == '__main__':
    records = []
    for r,cuts,bg in screen():
        for key in ('spectrum','level','background'):
            for balanced in (False,True):
                u,v = [choose(feature(z,key),balanced) for z in (bg if key=='background' else cuts)]
                records.append(dict(clip=r['clip'],cluster=r['cluster'],rho=r['rho'],truth=r['truth'],
                                    method=key,balanced=balanced,left=u,right=v,status=status(u,v,r['truth'])))
    save('decisions',records)
    summarize(records)
    print('absolute rho below .99')
    summarize([r for r in records if abs(r['rho'])<.99])
