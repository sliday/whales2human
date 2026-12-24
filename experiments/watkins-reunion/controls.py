"""Repeat the whole long-record placement search on 99 time-scrambled schedules."""
import argparse,json
from pathlib import Path
import numpy as np
from scipy import fft
from inputs import source,panel
from register import long_envelope,activity,template,TRAIN

def refit(y,b,n):
    hz=20;N=len(y)
    length=fft.next_fast_len(N+int(50*2.16*hz)+2)
    fft_y=fft.rfft(y,length);fft_q=fft.rfft(y*y,length)
    def best(box):
        highest=-100
        for scale in np.arange(.45,2.151,.05):
            w,m=template(box,scale,hz,TRAIN)
            lo,hi=np.where(m)[0][[0,-1]];w=w[lo:hi+1];m=m[lo:hi+1].astype(float);nw=len(w)
            norm=np.linalg.norm(w)
            if norm<1e-12:continue
            wz=fft.rfft(w[::-1],length);mz=fft.rfft(m[::-1],length)
            cov=fft.irfft(fft_y*wz,length)[nw-1:N];s=fft.irfft(fft_y*mz,length)[nw-1:N];ss=fft.irfft(fft_q*mz,length)[nw-1:N]
            v=cov/(norm*np.sqrt(np.maximum(ss-s*s/m.sum(),.006*m.sum())))
            highest=max(highest,float(v.max()))
        return highest
    true=best(b);rev=best(50-b[::-1,::-1]);dur=b[:,1]-b[:,0];gaps=np.diff(b[:,0])
    rng=np.random.default_rng(19720806);sco=[]
    for _ in range(n):
        t=np.r_[b[0,0],b[0,0]+np.cumsum(rng.permutation(gaps))]
        sco.append(best(np.c_[t,t+dur]))
    return {'observed':round(true,5),'reverse':round(rev,5),'n_schedules':n,
            'max_scrambled':round(max(sco),5),'n_at_least_observed':sum(x>=true for x in sco),
            'seed':19720806,'purpose':'registration control within one chosen recording; not a population or behavioral p-value'}
if __name__=='__main__':
    q=argparse.ArgumentParser(description=__doc__);q.add_argument('cache',type=Path);q.add_argument('--permutations',type=int,default=99)
    a=q.parse_args();b=panel(source(a.cache,'oceanusv2002wood.pdf'));y=activity(long_envelope(source(a.cache,'7200900P.flac')),20)
    print(json.dumps(refit(y,b,a.permutations),indent=2))
