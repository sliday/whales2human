"""Public replay. No prototype code or previously scored decisions required."""
from pathlib import Path
import csv
import hashlib
import json
import sys
import numpy as np
from scipy.signal import butter,sosfiltfilt
import soundfile as sf

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import id_lagtag as lt
import id_twoarrays as old
lt.old=old
root=Path(sys.argv[1])
outputs=Path(sys.argv[2])
outputs.mkdir(exist_ok=True,parents=True)
fs=16000
size=20*fs
sos=butter(4,[2000,7200],fs=fs,btype='bandpass',output='sos')
trials,target_rows,natural,changes=[],[],[],[]


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f,delimiter='\t' if path.suffix=='.tsv' else ','))


def write(name,rows):
    filename=f'id-maskpolicy-{name}.csv'
    p=outputs/filename
    with p.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    reference=here/filename
    if reference.exists() and reference.read_bytes()!=p.read_bytes():
        raise ValueError(f'check {name}')


tracks={}
for r in read(here/'id-twoarrays-main-marks.tsv'):
    t=tracks.setdefault(r['file'],{})
    if r['track']!='-':
        t[int(r['track'])]=np.cumsum(list(map(int,r['sample_deltas'].split(','))))
for r in read(here/'id-lagtag-interior.csv'):
    for name in (r['first'],r['second']):
        with np.load(root/'twoarrays-interior'/(Path(name).stem+'.npz')) as z:
            ts=np.rint(z['times']*fs).astype(int)
            labels=z['labels']
            tracks[name]={int(k):ts[labels==k] for k in np.unique(labels)}
for line in (here/'id-weakreverse-hashes.txt').read_text().splitlines():
    name,n,m,digest=line.split()
    raw=json.dumps(sorted((k,v.tolist()) for k,v in tracks[name].items()),separators=(',',':'))
    if hashlib.sha256(raw.encode()).hexdigest()!=digest:
        raise ValueError(name)


def links(a,b):
    return {k:round(d*fs) for k,(_,d,_) in lt.seeds(a,b).items()}


def windows(name,off):
    for i in range(9):
        start=i*size+off
        yield {k:(v[(v>=start)&(v<start+size)]-start)/fs for k,v in tracks[name].items()
               if np.any((v>=start)&(v<start+size))}


def run(r,folder,panel,reverse):
    src,dst=('second','first') if reverse else ('first','second')
    first,second=r[src],r[dst]
    offset=(int(r['offset'])-51)*fs
    xoff,yoff=(offset,0) if reverse else (0,offset)
    meta=dict(panel=panel,direction='reverse' if reverse else 'forward',file=first,day=first[8:16])
    blocks={}
    truth={}
    for i,(a,b) in enumerate(zip(windows(first,xoff),windows(second,yoff),strict=True)):
        lag=links(a,b)
        if len(lag)<2:
            continue
        pool=np.unique(np.rint(np.concatenate(list(b.values()))*fs).astype(int))+i*size
        blocks[i]=(a,b,lag,pool)
        for k,v in a.items():
            for t in v[(v>=12.02)&(v<16)]:
                q=i*size+round(t*fs)
                if q in truth:
                    raise ValueError('repeated query')
                truth[q]=k
    if not truth:
        return
    def load(field):
        path=folder/r[field]
        if hashlib.sha256(path.read_bytes()).hexdigest()!=r[field+'_sha256']:
            raise ValueError(path)
        with sf.SoundFile(path) as f:
            assert f.samplerate==fs and f.channels>=2
            return f.read()[:,1].copy()
    A,B=load(src),load(dst)
    scores={}
    def score(q,d):
        if (q,d) not in scores:
            u=q+xoff
            v=q+d+yoff
            x=sosfiltfilt(sos,A[u-800:u+800])[768:928]
            y=sosfiltfilt(sos,B[v-800:v+800])[608:1088]
            x=x-x.mean()
            s=np.r_[0,np.cumsum(y)]
            sq=np.r_[0,np.cumsum(y*y)]
            var=sq[160:]-sq[:-160]-(s[160:]-s[:-160])**2/160
            values=abs(np.correlate(y,x,'valid'))/np.sqrt((x@x)*var)
            assert np.isfinite(values).all()
            scores[q,d]=float(values.max())
        return scores[q,d]
    def decision(q,lag):
        pool=blocks[q//size][3]
        hits=[k for k,d in lag.items() if min(abs(pool-q-d))<=160]
        if len(hits)!=1:
            return 'ambiguous delay' if hits else 'no coincidence'
        k=hits[0]
        return (-score(q,lag[k]),q,k)
    def ranked(batch):
        return sorted(x for x in batch.values() if isinstance(x,tuple))
    def winners(order):
        return {q:k for _,q,k in order[:len(order)//2]}
    base={q:decision(q,blocks[q//size][2]) for q in sorted(truth)}
    initial=ranked(base)
    before=winners(initial)
    for q in sorted(truth):
        natural.append(dict(**meta,sample=q+xoff,known=int(truth[q] in blocks[q//size][2]),
                            called=int(isinstance(base[q],tuple)),accepted=int(q in before),
                            hit=int(before.get(q)==truth[q])))
    for i,(a,b,lag,_) in blocks.items():
        local=[q for q in sorted(truth) if q//size==i]
        for remove in sorted(lag):
            target=[q for q in local if truth[q]==remove]
            if not target:
                continue
            post={k:d for k,d in lag.items() if k!=remove}
            new=links({k:v for k,v in a.items() if k!=remove},b)
            assert post==new
            batch=base.copy()
            for q in local:
                batch[q]=decision(q,new) if len(new)>=2 else 'insufficient early tracks'
            after=ranked(batch)
            selected=winners(after)
            tag=dict(**meta,block=i,removed=remove,before=len(lag),remaining=len(new))
            tr=dict(**tag,n=len(target),offers0=len(initial),offers1=len(after),
                    kept0=len(before),kept1=len(selected))
            for region in ('same','other'):
                subset=[q for q in sorted(truth) if q not in target and (q//size==i)==(region=='same')]
                tr[region+'_n']=len(subset)
                for label in ('hit','wrong'):
                    def ids(z):
                        return {q for q in subset if q in z and (z[q]==truth[q])==(label=='hit')}
                    prev,nxt=ids(before),ids(selected)
                    tr[region+'_'+label+'_lost']=len(prev-nxt)
                    tr[region+'_'+label+'_added']=len(nxt-prev)
                    if label=='wrong':
                        for q in sorted(nxt-prev):
                            changes.append(dict(**tag,affected_block=q//size,sample=xoff+q,
                                                assigned=selected[q],target=truth[q],
                                                outside=int(truth[q] not in blocks[q//size][2])))
            trials.append(tr)
            for q in target:
                candidate=decision(q,post)
                issued=isinstance(candidate,tuple)
                keep=issued and len(before)>0 and candidate<=initial[len(before)-1]
                called=isinstance(batch[q],tuple)
                reason=('review' if q in selected else 'below batch cutoff') if called else batch[q]
                target_rows.append(dict(**tag,sample=xoff+q,was_hit=int(before.get(q)==remove),
                                        post_timing=int(issued),post_keep=int(keep),
                                        minimum_keep=int(keep and len(new)>=2),prototype_timing=int(called),
                                        prototype_keep=int(q in selected),reason=reason))


for panel,manifest,folder in [('transfer','id-twoarrays.csv','dual-audio'),('interior','id-lagtag-interior.csv','dual-interior')]:
    seen=set()
    for r in read(here/manifest):
        day=r['first'][8:16]
        if panel=='transfer' and day not in seen:
            seen.add(day)
            continue
        for direction in (False,True):
            run(r,root/folder,panel,direction)
write("changes",changes)
write('natural',natural)
write('trials',trials)
write('targets',target_rows)
print('panel direction day class n was_hit post_timing post_keep minimum_keep prototype_timing prototype_keep lost_cutoff added_cutoff')
for panel in ('transfer','interior'):
    for direct in ('forward','reverse'):
        def select(a):
            return [v for v in a if v['panel']==panel and v['direction']==direct]
        n=select(natural)
        print(panel,direct,'natural n known offers kept hits',len(n),*(sum(v[k] for v in n) for k in ('known','called','accepted','hit')))
        t=select(trials)
        print(panel,direct,'trials',len(t),'quota_changed',sum(v['kept0']!=v['kept1'] for v in t),
              *(f'{k}={sum(v[k] for v in t)}' for k in t[0] if k.startswith(('same_','other_'))))
        m=select(target_rows)
        for day in ['all'] + sorted({v['day'] for v in m}):
            for group in ('all','single','multi'):
                z=[v for v in m if day in ('all',v['day']) and group in ('all','single' if v['remaining']==1 else 'multi')]
                print(panel,direct,day,group,len(z),*(sum(v[k] for v in z) for k in
                      ('was_hit','post_timing','post_keep','minimum_keep','prototype_timing','prototype_keep')),
                      sum(v['minimum_keep']>v['prototype_keep'] for v in z),sum(v['minimum_keep']<v['prototype_keep'] for v in z))
