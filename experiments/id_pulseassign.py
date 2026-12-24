"""Assignment conditional on #2216 temporal correspondences."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import sys
import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist

HERE=Path(__file__).resolve().parent
METHODS=('independent','joint','independent_k','joint_k','mutual')
PANELS=(
    ('transfer','id-twoarrays.csv','id-crosspulse-pairs.csv','60fb29b8fbd3b7420cd47ffd665b76a459b9bbf2f90eb9ce3db78ad7af449f0c'),
    ('interior','id-lagtag-interior.csv','id-crosspulse-interior-pairs.csv','f0f520794265dd8dc363ab232f150fd89f3853a6e04e02dc2134970c633a1a16'))


def save(name,rows):
    with (HERE/f'id-pulseassign-{name}.csv').open('w') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def import_pairs(source):
    data=[]
    for panel,_,name,digest in PANELS:
        path=source/name
        if sha256(path.read_bytes()).hexdigest()!=digest:
            raise ValueError(path)
        with path.open() as f:
            for r in csv.DictReader(f):
                if r['split']==panel and r['shift_ms']=='0':
                    data.append({k:r[k] for k in ('split','stamp','block','a','b','top')})
    save('input',data)


def prepare(root,cache):
    import soundfile as sf
    sys.path.insert(0,str(HERE))
    import adeon_listener
    import id_crossmono_peaks as peaks
    import id_peakquality_data as quality
    quality.listener=adeon_listener
    cache.mkdir(parents=True,exist_ok=True)
    with (HERE/'id-pulseassign-input.csv').open() as f:
        stamps={r['stamp'] for r in csv.DictReader(f)}
    for panel,file,_,_ in PANELS:
        folder=root/('dual-audio' if panel=='transfer' else 'dual-interior')
        with (HERE/file).open() as f:
            for r in csv.DictReader(f):
                if r['first'].split('.')[1] not in stamps:
                    continue
                for key in ('first','second'):
                    digest=r[key+'_sha256']
                    path=folder/r[key]
                    if sha256(path.read_bytes()).hexdigest()!=digest:
                        raise ValueError(path)
                    data,fs=sf.read(path,dtype='float32')
                    if fs!=16000 or data.shape[1]!=4:
                        raise ValueError(path)
                    raw=data[:,1].copy()
                    del data
                    dense,_=peaks.extract(raw,adeon_listener)
                    v=np.concatenate(list(quality.features(raw,dense)))
                    parts=np.split(np.arange(len(dense)),np.flatnonzero(np.diff(np.floor(dense)))+1)
                    ids=np.sort(np.concatenate([g[np.argsort(-v[g,0],kind='stable')[:8]] for g in parts]))
                    np.savez(cache/(digest+'.npz'),t=dense[ids],v=v[ids][:,[0,*range(5,17)]])


def load(root,digest,times):
    with np.load(root/(digest+'.npz')) as z:
        t=z['t']
        loc=np.searchsorted(t,times/16000)
        if not np.array_equal(t[loc],times/16000):
            raise ValueError(digest)
        return z['v'][loc,1:13]


def blocks(root):
    manifest={}
    for _,file,_,_ in PANELS:
        with (HERE/file).open() as f:
            for r in csv.DictReader(f):
                manifest[r['first'].split('.')[1]]=r
    groups=defaultdict(list)
    with (HERE/'id-pulseassign-input.csv').open() as f:
        for r in csv.DictReader(f):
            groups[r['split'],r['stamp'],r['block']].append(r)
    for (panel,stamp,block),rows in groups.items():
        first,second=[load(root,manifest[stamp][k+'_sha256'],np.array([int(r[v]) for r in rows]))
                      for k,v in [('first','a'),('second','b')]]
        yield dict(split=panel,stamp=stamp,block=block,n=len(rows)),first,second,[float(r['top']) for r in rows]


def joint(d,k):
    n,m=d.shape
    # n-k dummy columns and m-k dummy rows. Dummy-to-dummy forbidden.
    z=np.zeros((n+m-k,n+m-k))
    z[:n,:m]=d
    z[n:,m:]=np.inf
    i,j=linear_sum_assignment(z)
    keep=(i<n)&(j<m)
    assert keep.sum()==k
    return i[keep],j[keep]


def solve(x,y):
    # Map solver output back to caller order only after all choices.
    a=np.lexsort(x.T[::-1])
    b=np.lexsort(y.T[::-1])
    d=cdist(x[a],y[b],'sqeuclidean')
    n,m=d.shape
    nearest=d.argmin(axis=1)
    reverse=d.argmin(axis=0)
    ids=np.arange(n)
    best=ids[reverse[nearest]==ids]
    k=len(best)
    order=np.argsort(d[ids,nearest],kind='stable')
    ties=int(((d==d.min(1,keepdims=True)).sum(1)>1).sum())
    ties+=int(((d==d.min(0,keepdims=True)).sum(0)>1).sum())
    result={}
    for method,(i,j) in zip(METHODS,[(order[:m],nearest[order[:m]]),joint(d,m),
                                     (order[:k],nearest[order[:k]]),joint(d,k),(best,nearest[best])]):
        assigned=np.full(n,-1)
        assigned[a[i]]=b[j]
        result[method]=assigned
    return result,ties


def evaluate(root):
    for meta,x,y,top in blocks(root):
        ids=np.arange(len(x))
        for missing in range(-1,len(x)):
            present=ids[ids!=missing]
            solutions,ties=solve(x,y[present])
            check,_=solve(x[::-1],y[present][::-1])
            row=dict(**meta,missing=missing,ties=ties)
            for name,assigned in solutions.items():
                inverse=check[name][::-1]
                assert np.array_equal(assigned,np.where(inverse<0,-1,len(present)-1-inverse))
                choices=np.where(assigned<0,-1,present[assigned])
                if name=='independent' and missing==-1:
                    assert np.array_equal(choices==ids,top)
                row[name]=' '.join(map(str,choices))
            yield row


def metrics(row):
    n,missing=int(row['n']),int(row['missing'])
    ids=np.arange(n)
    represented=n-int(missing>=0)
    pick={k:np.fromstring(row[k],dtype=int,sep=' ') for k in METHODS}
    mutual=(pick['mutual']>=0).sum()
    assert mutual>=1
    for name,p in pick.items():
        ref=pick['independent' if name in METHODS[:2] else 'independent_k']
        hit=p==ids
        calls=int((p>=0).sum())
        assert calls==(represented if name in METHODS[:2] else mutual)
        assert missing<0 or missing not in p
        excess=calls-len(set(p[p>=0]))
        if name.startswith('joint') or name=='mutual':
            assert not excess
        yield name,dict(calls=calls,correct=int(hit.sum()),excess=excess,
                        gains=int((hit&(ref!=ids)).sum()),losses=int((~hit&(ref==ids)).sum()),
                        precision=hit.sum()/calls,recovery=hit.sum()/represented,
                        false_missing=int(missing>=0 and p[missing]>=0),
                        coverage=calls/n,uniform=1/n)


def summary(rows):
    by=defaultdict(list)
    for r in rows:
        for name,stats in metrics(r):
            by[r['split'],int(r['missing'])>=0,name].append((r,stats))
    for (panel,masked,name),items in by.items():
        dates=sorted({r['stamp'][:8] for r,_ in items})
        for d in ['all','n>=3',*dates,*['-'+day for day in dates]]:
            p=[(r,s) for r,s in items if d=='all' or d==r['stamp'][:8] or
               (d=='n>=3' and int(r['n'])>=3) or
               (d.startswith('-') and r['stamp'][:8]!=d[1:])]
            groups=defaultdict(list)
            for r,s in p:
                groups[r['stamp'][:8],r['stamp'],r['block']].append(list(s.values()))
            out=dict(split=panel,masked=int(masked),method=name,scope=d,trials=len(p),
                     a_count=sum(int(r['n']) for r,s in p),tied=sum(int(r['ties'])>0 for r,s in p))
            for k in ('calls','correct','excess','gains','losses','false_missing'):
                out[k]=sum(s[k] for r,s in p)
            for k in ('blocks','files','dates'):
                out[k]=len(groups)
                above=defaultdict(list)
                for key,v in groups.items():
                    above[key[:-1]].append(np.mean(v,axis=0))
                groups=above
            avg=dict(zip(p[0][1].keys(),np.mean(groups[()],axis=0)))
            for k in ('precision','recovery','false_missing','coverage','uniform'):
                out['mean_'+k]=avg[k]
            yield out


if __name__=='__main__':
    if sys.argv[1]=='--prepare':
        prepare(Path(sys.argv[2]),Path(sys.argv[3]))
    elif sys.argv[1]=='--import':
        import_pairs(Path(sys.argv[2]))
    else:
        if sys.argv[1]=='--replay':
            with (HERE/'id-pulseassign-decisions.csv').open() as f:
                rows=list(csv.DictReader(f))
        else:
            rows=list(evaluate(Path(sys.argv[1])))
            save('decisions',rows)
        save('results',list(summary(rows)))
