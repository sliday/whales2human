"""Rank lags with early peaks, then count late coincidences."""
import csv
from collections import defaultdict
from pathlib import Path
import sys
import hashlib
import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import adeon_listener
import id_crossmono_peaks as peaks
import id_peakquality_data as quality
from id_crossmono_repeat import votes, L
quality.listener = adeon_listener

SHIFTS = (0,-500,500,-100,100)
METHODS = ('time','spectrum','level','uniform')


def sparse(path, digest, cache):
    out = cache/(digest+'.npz')
    if not out.exists():
        if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
            raise ValueError(path)
        data,fs = sf.read(path,dtype='float32')
        if fs!=16000 or data.shape[1]!=4:
            raise ValueError(path)
        raw = data[:,1].copy()
        del data
        dense,_ = peaks.extract(raw,adeon_listener)
        v = np.concatenate(list(quality.features(raw,dense)))
        parts = np.split(np.arange(len(dense)),np.flatnonzero(np.diff(np.floor(dense)))+1)
        ids = np.sort(np.concatenate([g[np.argsort(-v[g,0],kind='stable')[:8]] for g in parts]))
        np.savez(out,t=dense[ids],v=v[ids][:,[0,*range(5,17)]])
    with np.load(out) as z:
        return z['t'], z['v']


def shortlist(a,b):
    v = votes(a,b)
    if v.max()<8:
        return []
    order = sorted(L[v>=v.max()-1].tolist(),key=lambda z:(-v[z+2000],abs(z),z))
    keep = []
    for lag in order:
        if all(abs(lag-prior)>20 for prior in keep):
            keep.append(lag)
    return keep


def wins(distance):
    d = distance.diagonal()[:,None]
    return (2*int((distance>d).sum())+int((distance==d).sum())-len(d))


def early(a,b,x,y):
    scored = []
    for lag in shortlist(a,b):
        i,j = np.where(abs(a[:,None]+lag/1000-b)<=.0025000001)
        n = len(i)
        assert n==len(set(i))==len(set(j))
        diff = x[i,None,:]-y[j]
        spec = wins(np.linalg.norm(diff[:,:,1:],axis=-1))
        level = wins(abs(diff[:,:,0]))
        scored.append(dict(lag=lag,votes=n,spectrum=spec/(2*n*(n-1)),level=level/(2*n*(n-1))))
    return scored


def evaluate(root,cache,interior):
    seen = set()
    name = 'id-lagtag-interior.csv' if interior else 'id-twoarrays.csv'
    audio = root/('dual-interior' if interior else 'dual-audio')
    with (HERE/name).open() as f:
        for r in csv.DictReader(f):
            stamp = r['first'].split('.')[1]
            day = stamp[:8]
            split = 'interior' if interior else ('transfer' if day in seen else 'screen')
            seen.add(day)
            print(split,stamp,file=sys.stderr,flush=True)
            a,x = sparse(audio/r['first'],r['first_sha256'],cache)
            b,y = sparse(audio/r['second'],r['second_sha256'],cache)
            b = b-(int(r['offset'])-51)
            for block in range(9):
                p,q = a-block*20,b-block*20
                i,j = (p>=2)&(p<7),(q>=0)&(q<10)
                choices = early(p[i],q[j],x[i],y[j])
                if not choices:
                    continue
                gap = choices[0]['votes']-choices[1]['votes'] if len(choices)>1 else 2
                later = p[(p>=12.51)&(p<17.49)]
                pool = q[(q>=10)&(q<20)]
                for k,row in enumerate(choices):
                    counts = {}
                    for shift in SHIFTS:
                        m = abs(later[:,None]+(row['lag']+shift)/1000-pool)<=.0050000001
                        assert (m.sum(0)<=1).all() and (m.sum(1)<=1).all()
                        counts['hits_'+str(shift)] = int(m.sum())
                    yield dict(split=split,day=day,stamp=stamp,block=block,
                               gap=gap,option=k,queries=len(later),**row,**counts)


def summarize(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r['split'],r['day'],r['stamp'],r['block']].append(r)
    for split in ('transfer','screen','interior'):
        for panel in ('ambiguous','tie','one','supported'):
            results = {}
            for (s,day,stamp,block),opts in groups.items():
                if s!=split or opts[0]['gap'] not in dict(ambiguous=(0,1),tie=(0,),one=(1,),supported=(0,1,2))[panel]:
                    continue
                frac = np.array([[o['hits_'+str(sh)]/max(1,o['queries']) for sh in SHIFTS] for o in opts])
                rank = [0,*[np.argmax([r[k] for r in opts]) for k in ('spectrum','level')]]
                f = np.vstack((frac[rank],frac.mean(0)))
                adj = f[:,0]-f[:,1:3].mean(1)
                short = f[:,0]-f[:,3:5].mean(1)
                change = np.array([*[int(j!=0) for j in rank],1-1/len(opts)])
                results[day,stamp,block] = np.column_stack((change,adj>adj[0]+1e-12,
                                                           adj<adj[0]-1e-12,f,adj,short))
            dates = sorted({k[0] for k in results})
            for scope in ['all',*dates,*['-'+d for d in dates]]:
                byfile = defaultdict(list)
                for (d,name,i),v in results.items():
                    if scope in ('all',d) or (scope.startswith('-') and scope[1:]!=d):
                        byfile[d,name].append(v)
                if not byfile:
                    continue
                byday = defaultdict(list)
                for (d,name),vv in byfile.items():
                    byday[d].append(np.mean(vv,axis=0))
                avg = np.mean([np.mean(v,axis=0) for v in byday.values()],axis=0)
                data = np.concatenate(list(byfile.values()))
                for i,method in enumerate(METHODS):
                    yield dict(split=split,panel=panel,scope=scope,method=method,
                               days=len(byday),files=len(byfile),blocks=len(data),
                               changed=data[:,i,0].sum(),wins=int(data[:,i,1].sum()),
                               losses=int(data[:,i,2].sum()),
                               **{k:avg[i,j] for j,k in enumerate(
                                   ['raw','minus500','plus500','minus100','plus100','adjusted','short'],3)})


def check():
    fsets,dsets=[],[]
    for name in ('id-twoarrays.csv','id-lagtag-interior.csv'):
        with (HERE/name).open() as f:
            entries=[(r[k],r[k+'_sha256']) for r in csv.DictReader(f) for k in ('first','second')]
        fsets.extend(entries)
        dsets.append({name.split('.')[1][:8] for name,_ in entries})
    assert not dsets[0]&dsets[1]
    assert len({n for n,_ in fsets})==len({h for _,h in fsets})==len(fsets)==132


def save(name,rows):
    with (HERE/f'id-lagrescue-{name}.csv').open('w') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def replay():
    with (HERE/'id-lagrescue-candidates.csv').open() as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k in r:
            if k not in ('split','stamp','day'):
                r[k] = float(r[k]) if k in ('spectrum','level') else int(r[k])
    return rows


if __name__=='__main__':
    check()
    if sys.argv[1:]==['--replay']:
        records=replay()
    else:
        root,cache=map(Path,sys.argv[1:])
        cache.mkdir(parents=True,exist_ok=True)
        records=[r for flag in (False,True) for r in evaluate(root,cache,flag)]
        save('candidates',records)
    save('results',list(summarize(records)))
