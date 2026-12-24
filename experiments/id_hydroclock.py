"""Fixed HydroMoth frequency-response transfer and waveform similarity audit."""
from contextlib import redirect_stdout
import csv
from hashlib import sha256
import io
from pathlib import Path
import runpy
import sys
import tempfile

import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
from scipy.stats import theilslopes

here = Path(__file__).resolve().parent
first,second,root = map(Path,sys.argv[1:])
fs = 48000
offsets = {9:240,11:288,15:-14592}
width = 480
radius = 144


def checked(path,digest):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest()==digest
    return raw


with tempfile.TemporaryDirectory() as tmp:
    for name,pin in [('id_externalpanel.py','4c90d57e43a873ec5219e597d784b074021a1e23b6667ddff6a634f8fbee39b4'),
                     ('id-externalpanel-hashes.txt','0835d51f76496aae324d880822b7a2a3ce757c7faef042a15c29245cfa6f473b')]:
        (Path(tmp)/name).write_bytes(checked(first/name,pin))
    sys.argv = ['reader',str(root)]
    with redirect_stdout(io.StringIO()):
        base = runpy.run_path(str(Path(tmp)/'id_externalpanel.py'))
detect = base['detect']
checked(second/'id-hydroblind-decisions.csv','f8b7da2aa40e96ce2e6102cccedd2ff83864334c25f526334d0d82e6aab370d6')
checked(second/'id-hydroblind-hashes.txt','a3d5a95e430b96e07c935314f84c5b1f335189388252ec2f22db1c71c9a792e1')
with (second/'id-hydroblind-decisions.csv').open() as f:
    previous = {(r['panel'],int(r['device']),int(r['query'])):r for r in csv.DictReader(f)
                if r['metric']=='spectrum'}
files = []
for manifest in (first/'id-externalpanel-hashes.txt',second/'id-hydroblind-hashes.txt'):
    group = {}
    for line in manifest.read_text().splitlines():
        filename,digest = line.split()
        path = root/filename
        checked(path,digest)
        group[int(filename[3:5])] = path
    files.append(group)


def tiles(z,t):
    return z[t[:,None]+np.arange(width)]


def background(a,b,offset,begin,end):
    t = np.arange(begin*fs,end*fs,width)
    for peaks,starts in ((detect(a),t),(detect(b),t+offset)):
        distance = starts[:,None]-peaks
        tmask = ((distance<=1200)&(distance>=-width-1200)).any(1)
        if starts is t:
            good = ~tmask
        else:
            good &= ~tmask
    return t[good]


def spectra(w):
    return np.fft.rfft((w-w.mean(1,keepdims=True))*np.hanning(width),axis=1)[:,30:201]


def corr_search(x,y):
    # y includes 144 samples of search margin at either end.
    assert len(x)==width and len(y)==width+2*radius
    def rolling(v):
        s = np.r_[0,np.cumsum(v)]
        return s[width:]-s[:-width]
    a = x-x.mean()
    scale = np.sqrt((a@a)*np.maximum(0,rolling(y*y)-rolling(y)**2/width))
    assert scale.min()>0
    return np.correlate(y,a,'valid')/scale


def lags(a,b,starts,offset):
    return np.stack([corr_search(a[t:t+width],b[t+offset-radius:t+offset+width+radius])
                     for t in starts])


def unit(w):
    norm = np.linalg.norm(w,axis=1,keepdims=True)
    assert norm.min()>0
    return w/norm


def diagnostics(u,v):
    a,b = spectra(u),spectra(v)
    msc = abs((a.conj()*b).sum(0))**2/((abs(a)**2).sum(0)*(abs(b)**2).sum(0))
    x,y = unit(u-u.mean(1,keepdims=True)),unit(v-v.mean(1,keepdims=True))
    return np.median(abs((x*y).sum(1))),np.median(msc)


def calibration(n):
    a,b = [base['audio'][k][0] for k in (n,n+1)]
    off = offsets[n]
    t = background(a,b,off,1,19)
    assert len(t)>=100
    power = [np.mean(abs(spectra(tiles(z,i)))**2,axis=0) for z,i in ((a,t),(b,t+off))]
    ratio = np.sqrt(power[1]/power[0])
    assert np.isfinite(ratio).all() and ratio.min()>0
    r = lags(a,b,t,off).mean(0)
    k = np.argmax(abs(r))
    print('fit',n,len(t),'residual mean_r ratio_quartiles',k-radius,round(r[k],6),
          np.round(np.quantile(ratio,[.25,.5,.75]),4))
    return ratio,k-radius


def raw_check(paths,n,t,delta):
    _,a = wavfile.read(paths[n])
    _,b = wavfile.read(paths[n+1])
    u = tiles(a,t)
    poly = np.clip(np.rint(resample_poly(b.astype(float),1,4)),-32768,32767)
    shifted = t+offsets[n]+delta
    eq,coeff = [],[]
    for z in [b[j::4] for j in range(4)]+[poly]:
        v = tiles(z,shifted)
        eq.append(np.mean(u==v,axis=1))
        assert np.min(np.ptp(u.astype(float),axis=1))>0
        coeff.append(abs((unit(u-u.mean(1,keepdims=True))*unit(v-v.mean(1,keepdims=True))).sum(1)))
    return np.max(eq,axis=0),np.max(coeff,axis=0)


def rank(n,a,b,qa,rb,bank,minute):
    output = []
    for shift in (0,1440):
        panel = ('replay' if not minute else 'next') if not shift else 'background'
        if shift and not minute:
            continue
        x = abs(spectra(tiles(a,qa-96-shift)))
        y = unit(abs(spectra(tiles(b,bank-96-shift))))
        ratio = calibration_data[n][0]
        other = calibration_data[{9:11,11:15,15:9}[n]][0]
        for method,response in [('raw',1.),('corrected',ratio),('inverse',1/ratio),('other',other)]:
            distances = np.maximum(0,1-unit(x*response)@y.T)
            for i,j,d in zip(qa,rb,distances):
                win = int(bank[d.argmin()])+20*fs
                target = int(j)+20*fs
                query = int(i)+20*fs
                credit = float(d[bank==j][0]==d.min())/(d==d.min()).sum()
                if method=='raw':
                    old = previous[panel,n,query]
                    assert (int(old['reference']),int(old['candidates']),int(old['winner']),
                            float(old['credit']))==(target,len(bank),win,credit)
                output.append(dict(panel=panel,device=n,query=query,reference=target,
                                   candidates=len(bank),method=method,winner=win,credit=credit))
    return output


calibration_data = {n:calibration(n) for n in offsets}
decisions,peaks = [],[]
for n,off in offsets.items():
    fixed = off+calibration_data[n][1]
    for minute,paths in enumerate(files):
        a,b = [base['read'](paths[k])[1] for k in (n,n+1)]
        ia,ib = detect(a),detect(b)
        ia = ia[(ia>=3*fs)&(ia<32*fs)]
        ib = ib[(ib>=2*fs)&(ib<33*fs)]
        qa,rb = np.array(base['matches'](ia,ib,off//48)).T
        decisions.extend(rank(n,a,b,qa,rb,ib,minute))
        for kind,t in [('background',background(a,b,off,3,32)),('pulse',qa-96)]:
            u,v = tiles(a,t),tiles(b,t+fixed)
            print('fixed',n,minute,kind,len(t),'abs_r msc rotation',
                  np.round([*diagnostics(u,v),*diagnostics(u,np.roll(v,1,axis=0))],6))
        rs = lags(a,b,qa-96,off)
        best = np.argmax(abs(rs),axis=1)
        coeff = rs[np.arange(len(qa)),best]
        delta = best-radius
        equal,raw_r = raw_check(paths,n,qa-96+20*fs,delta)
        for i,j,k,r,f,c in zip(qa,rb,delta,coeff,equal,raw_r):
            peaks.append(dict(device=n,minute=minute,query=i+20*fs,reference=j+20*fs,
                              lag_residual=k,filtered_r=r,best_exact_fraction=f,best_raw_abs_r=c))
        print('local',n,minute,len(qa),'lag quartiles abs_r quartiles',
              np.round(np.quantile(delta,[.25,.5,.75]),4),np.round(np.quantile(abs(coeff),[.25,.5,.75]),6),
              'exact max_fraction median_abs_raw',int(sum(equal==1)),round(equal.max(),6),
              round(np.median(raw_r),6))
    group = [r for r in peaks if r['device']==n]
    slope = theilslopes([r['lag_residual'] for r in group],
                        [r['query']/fs+60*r['minute'] for r in group]).slope
    print('slope',n,'samples/s ppm',round(slope,6),round(1e6*slope/fs,6))

for panel in ('replay','next','background'):
    scores = []
    for n in offsets:
        group = [r for r in decisions if r['panel']==panel and r['device']==n]
        assert len(group)==4*sum(k[0]==panel and k[1]==n for k in previous)
        counts = [sum(r['credit'] for r in group if r['method']==m)
                  for m in ('raw','corrected','inverse','other')]
        print(panel,n,len(group)//4,'raw corrected inverse other',*counts)
        scores.append(np.array(counts)/(len(group)//4))
    print(panel,'May mean',np.round(np.mean(scores[:2],axis=0),5),'June',np.round(scores[2],5))
for name,rows in [('peaks',peaks),('decisions',decisions)]:
    with (here/f'id-hydroclock-{name}.csv').open('w') as f:
        out = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(rows)
