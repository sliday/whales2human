"""Exhaustive deletion of up to two candidate pulses heard on all four receivers.

This deliberately adversarial measurement test concerns one encounter; it does not
mean the omitted pulses were erroneous. A guard can reject unstable lags, not
authenticate echoes, named sources or positions.
"""
import argparse,itertools,json
from pathlib import Path
import numpy as np
from scipy import ndimage,signal
from inputs import source,channels,panel
from core import FS,PAIRS,LABELS,SETTINGS,peaks,match

def fits(w,tt,band,mic):
    z={}
    for i,j in itertools.permutations(range(4),2):
        a=[match(w[i],w[j],t,band) for t in tt[i]]
        if not a:return []
        grid=a[0][0]; raw=np.stack([v[1]for v in a])
        smooth=ndimage.maximum_filter1d(raw,round(.9/(grid[1]-grid[0]))+1,axis=1)
        z[i,j]=(grid,raw,smooth)
    def direct(i,j,drop):
        grid,raw,smooth=z[i,j]; keep=np.ones(len(raw),bool); keep[drop]=False
        if sum(keep)<3:return np.nan
        pooled=np.median(smooth[keep],axis=0);sub=abs(grid-grid[pooled.argmax()])<=.55
        return np.median(grid[sub][np.argmax(raw[keep][:,sub],axis=1)])
    def score(drop):
        ff=np.array([direct(i,j,drop[i])for i,j in PAIRS])
        bb=np.array([direct(j,i,drop[j])for i,j in PAIRS])
        vec=(ff-bb)/2
        if not np.isfinite(vec).all():return None
        M=np.zeros((4,4))
        for (i,j),val in zip(PAIRS,vec):M[i,j]=val;M[j,i]=-val
        trip=max(abs(M[i,j]+M[j,k]+M[k,i])for i,j,k in itertools.combinations(range(4),3))
        return vec,float(max(abs(ff+bb))),float(trip)
    ref=score([[]for _ in range(4)])
    if ref is None:return []
    offs=np.r_[0,ref[0][:3]]/1000
    seq=sorted((t-offs[i],i,k)for i in range(4)for k,t in enumerate(tt[i]))
    allgroups=[]
    for t,i,k in seq:
        if not allgroups or t-allgroups[-1][0][0]>.0015 or any(y[1]==i for y in allgroups[-1]):allgroups.append([])
        allgroups[-1].append((t,i,k))
    groups=[g for g in allgroups if len(g)==mic]
    cases=[]
    for n in range(3):
        for ids in itertools.combinations(range(len(groups)),n):
            drop=[[]for _ in range(4)]
            for q in ids:
                for _,i,k in groups[q]:drop[i].append(k)
            cases.append((ids,score(drop)))
    return cases

def summary(windows,seq,k,quality=None):
    out={}
    for center in [1,3,5,7]:
        adj=[center-1,center,center+1]; t=windows.mean(axis=1)
        f=(t[center]-t[adj[0]])/(t[adj[2]]-t[adj[0]])
        allcase=[[a for a in seq[b]if len(a[0])<=k]for b in adj]
        if any(not a for a in allcase):raise ValueError('missing whole bar')
        rows=[[a for a in cases if a[1] is not None and (quality is None or max(a[1][1:])<=quality)]for cases in allcase]
        if any(not candidates for candidates in rows):
            out[str(center+1)]=None;continue
        a,n,b=[np.stack([v[1][0]for v in z]) for z in rows]
        u=n.min(0)-(1-f)*a.max(0)-f*b.max(0); v=n.max(0)-(1-f)*a.min(0)-f*b.min(0)
        # Lower bound on a maximum and the exact upper attained by an actual triple.
        bounds=[max(np.maximum(0,np.maximum(u,-v))),max(np.maximum(abs(u),abs(v)))]
        d=[n[0]-(1-f)*a-f*b[0],n-(1-f)*a[0]-f*b[0],n[0]-(1-f)*a[0]-f*b]
        wi=max((float(np.max(abs(p))),j,i)for j,mat in enumerate(d)for i,p in enumerate(mat))
        worst,j,i=wi;ids,(_,rec,tri)=rows[j][i]
        out[str(center+1)]={'interval_ms':np.round(bounds,4).tolist(),'missing_possible':any(len(x)!=len(y)for x,y in zip(allcase,rows)),
        'greatest_single_bar_ms':round(worst,4),'witness_bar':adj[j]+1,'witness_zero_based_four_receiver_groups':list(ids),
        'witness_max_reciprocity_ms':round(rec,4),'witness_max_triangle_ms':round(tri,4)}
    return out
def run(cache,primary):
    raw=channels(source(cache,'7200900F.flac'));offs,rate=primary['combined_clock_offset_rate']
    windows=offs+rate*panel(source(cache,'oceanusv2002wood.pdf'))
    arr=[signal.resample_poly(raw[c].astype(float)/32768,1,2)for c in LABELS];out=[]
    for band,db,shrink,guard in SETTINGS:
        sos=signal.butter(4,band,btype='bandpass',fs=FS,output='sos');w=[signal.sosfilt(sos,z)for z in arr]
        pts=[peaks(z,windows,db,shrink,guard)for z in w]
        rr=[fits(w,[p[b]for p in pts],band,4)for b in range(9)]
        report={str(k):summary(windows,rr,k)for k in (0,1,2)}
        # Optional post-hoc sanity filter: reciprocal and three-sensor closure errors.
        report['post_hoc_quality_ms']={str(q):summary(windows,rr,2,q)for q in (.3,1,3)}
        out.append(report)
    return out
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('cache',type=Path);p.add_argument('primary',type=Path)
    q=p.parse_args();print(json.dumps(run(q.cache,json.loads(q.primary.read_text())),indent=2,allow_nan=False))
