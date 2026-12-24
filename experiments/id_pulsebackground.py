"""Fixed AMAR bilateral windows. Read verified local FLACs only."""
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import csv
import sys
import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import adeon_listener
import id_crossmono_peaks as peaks

MODES = ('center','before','after','difference')
FLAGS = ('a_before','a_after','b_before','b_after')
KEYS = ('split','stamp','block','a','b','rank','near','top')


def save(name,rows):
    with (HERE/f'id-pulsebackground-{name}.csv').open('w') as f:
        writer=csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def import_pairs(source):
    rows = []
    for split,name,digest in [
        ('transfer','id-crosspulse-pairs.csv','60fb29b8fbd3b7420cd47ffd665b76a459b9bbf2f90eb9ce3db78ad7af449f0c'),
        ('interior','id-crosspulse-interior-pairs.csv','f0f520794265dd8dc363ab232f150fd89f3853a6e04e02dc2134970c633a1a16')]:
        path = source/name
        if sha256(path.read_bytes()).hexdigest()!=digest:
            raise ValueError(name)
        with path.open() as f:
            for r in csv.DictReader(f):
                if r['split']==split and r['shift_ms']=='0':
                    rows.append({k:r[k] for k in KEYS})
    save('input',rows)


def shape(raw,centers):
    hz = np.fft.rfftfreq(256,1/16000)
    edges = np.linspace(500,7800,13)
    windows = raw[centers[:,None]+np.arange(-64,64)].astype(float)
    windows -= windows.mean(1,keepdims=True)
    power = abs(np.fft.rfft(windows*np.hanning(128),n=256,axis=1))**2
    power /= np.maximum(power[:,(hz>=500)&(hz<=7800)].sum(1,keepdims=True),1e-12)
    z = np.stack([power[:,(hz>=lo)&(hz<hi)].mean(1)
                  for lo,hi in zip(edges,edges[1:])],axis=1)
    z = 10*np.log10(z+1e-12)
    return z-z.mean(1,keepdims=True)


def extract(job):
    path,digest,centers,cache = job
    out = cache/(digest+'.npz')
    if not out.exists():
        if sha256(path.read_bytes()).hexdigest()!=digest:
            raise ValueError(path)
        data,fs=sf.read(path,dtype='float32')
        if fs!=16000 or data.shape[1]!=4:
            raise ValueError(path)
        raw=data[:,1].copy()
        del data
        assert min(centers)>=192 and max(centers)+192<=len(raw)
        dense=np.rint(peaks.extract(raw,adeon_listener)[0]*fs).astype(int)
        at=np.searchsorted(dense,centers)
        assert np.array_equal(dense[at],centers)
        padded=np.r_[-10**9,dense,10**9]
        overlap=np.column_stack((centers-padded[at]<256,padded[at+2]-centers<256))
        c,b,a=[shape(raw,centers+delta) for delta in (0,-128,128)]
        np.savez(out,centers=centers,overlap=overlap,z=np.stack([c,b,a,c-(b+a)/2],axis=1))
    with np.load(out) as z:
        assert np.array_equal(z['centers'],centers)
        return z['overlap'],z['z']


def files(root,cache):
    with (HERE/'id-pulsebackground-input.csv').open() as f:
        inputs=defaultdict(list)
        for r in csv.DictReader(f):
            inputs[r['stamp']].append(r)
    for name,folder in [('id-twoarrays.csv','dual-audio'),('id-lagtag-interior.csv','dual-interior')]:
        with (HERE/name).open() as f:
            for r in csv.DictReader(f):
                stamp=r['first'].split('.')[1]
                if stamp not in inputs:
                    continue
                rows=inputs.pop(stamp)
                jobs=[(root/folder/r[k],r[k+'_sha256'],np.array([int(t[s]) for t in rows]),cache)
                      for k,s in [('first','a'),('second','b')]]
                yield rows,jobs
    assert not inputs


def prepare(root,cache,workers):
    cache.mkdir(parents=True,exist_ok=True)
    jobs=[j for _,pair in files(root,cache) for j in pair]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for i,_ in enumerate(pool.map(extract,jobs)):
            print(i+1,len(jobs),file=sys.stderr,flush=True)


def score(root,cache):
    for rows,jobs in files(root,cache):
        (oa,xa),(ob,xb)=map(extract,jobs)
        blocks=defaultdict(list)
        for i,r in enumerate(rows):
            blocks[r['block']].append(i)
        for block,ix in blocks.items():
            n=len(ix)
            b=np.array([int(rows[i]['b']) for i in ix])
            assert n>1 and (np.diff(b)>0).all()
            separation=abs(b[:,None]-b)
            np.fill_diagonal(separation,separation.max()+1)
            nearest=np.argmin(separation,axis=1)
            d=np.linalg.norm(xa[ix][:,None,:,:]-xb[ix][None,:,:,:],axis=-1)
            for h,i in enumerate(ix):
                out={k:rows[i][k] for k in KEYS[:5]}
                out.update(zip(FLAGS,map(int,np.r_[oa[i],ob[i]])))
                for m,method in enumerate(MODES):
                    v=d[h,:,m]
                    rank=((v>v[h]).sum()+.5*((v==v[h]).sum()-1))/(n-1)
                    near=float(v[nearest[h]]>v[h])+.5*(v[nearest[h]]==v[h])
                    top=float(v[h]==v.min())/(v==v.min()).sum()
                    for stat,value in [('rank',rank),('near',near),('top',top)]:
                        if m==0 and value!=float(rows[i][stat]):
                            raise ValueError((out,stat,value))
                        out[method+'_'+stat]=value
                yield out


def summary(rows):
    for split in ('transfer','interior'):
        panel=[r for r in rows if r['split']==split]
        dates=sorted({r['stamp'][:8] for r in panel})
        for clean in (False,True):
            subset=[r for r in panel if not clean or not any(int(r[f]) for f in FLAGS)]
            for scope in ['all',*dates,*['-'+day for day in dates]]:
                p=[r for r in subset if scope in ('all',r['stamp'][:8]) or
                   (scope.startswith('-') and r['stamp'][:8]!=scope[1:])]
                if not p:
                    continue
                names=[m+'_'+k for m in MODES for k in ('rank','near','top')]
                data=defaultdict(list)
                for r in p:
                    data[r['stamp'][:8],r['stamp'],r['block']].append([float(r[k]) for k in names])
                result=dict(split=split,unflagged_only=int(clean),scope=scope,queries=len(p),
                            flagged=sum(any(int(r[f]) for f in FLAGS) for r in p),
                            **{f:sum(int(r[f]) for r in p) for f in FLAGS})
                for k in ('blocks','files','dates'):
                    result[k]=len(data)
                    above=defaultdict(list)
                    for key,v in data.items():
                        above[key[:-1]].append(np.mean(v,axis=0))
                    data=above
                result.update(zip(names,np.mean(data[()],axis=0)))
                yield result


if __name__=='__main__':
    if sys.argv[1]=='--import':
        import_pairs(Path(sys.argv[2]))
    else:
        if sys.argv[1]=='--replay':
            with (HERE/'id-pulsebackground-scores.csv').open() as f:
                rows=list(csv.DictReader(f))
        else:
            root,cache=map(Path,sys.argv[1:3])
            prepare(root,cache,int(sys.argv[3]) if len(sys.argv)>3 else 1)
            rows=list(score(root,cache))
            save('scores',rows)
        save('results',list(summary(rows)))
