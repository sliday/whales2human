"""One additional candidate on every frozen counting window."""
from collections import Counter, defaultdict
import csv
from hashlib import file_digest
from pathlib import Path
import sys

import numpy as np
import soundfile as sf
import xlrd
from scipy.signal import butter, find_peaks, sosfiltfilt


here = Path(__file__).resolve().parent
root,table,internal,external = map(Path,sys.argv[1:])
manifest = {}
for k in ('paired-opening','inputs','may-audio'):
    for line in (here/(k+'.sha256')).read_text().splitlines():
        if line.strip():
            digest,name = line.split(maxsplit=1)
            manifest[name] = digest


def checked(path,digest):
    with path.open('rb') as f:
        if file_digest(f,'sha256').hexdigest()!=digest:
            raise ValueError(path)
    return path


def rows_for_file(panel,name,fs):
    rel = f'{panel}/{name}.xls'
    sheet = xlrd.open_workbook(str(checked(root/rel,manifest[rel]))).sheet_by_index(0)
    by_second = defaultdict(list)
    seen = set()
    for i in range(int(panel=='S04'),sheet.nrows):
        times = tuple(round(v*fs) for v in sheet.row_values(i)[4*int(panel=='S04'):]
                      if isinstance(v,(int,float)))
        if times in seen:
            continue
        seen.add(times)
        for t in times:
            by_second[t//fs].append((t%fs,i+1))
    return by_second


def lookup(path,digest):
    with checked(path,digest).open() as f:
        return {(r['file'],r['second']):r for r in csv.DictReader(f)}


def detect(f,sos,j,r):
    fs = f.samplerate
    ms = fs//1000
    a,b = j*fs-20*ms,(j+1)*fs+20*ms
    lo,hi = max(0,a),min(len(f),b)
    f.seek(lo)
    x = f.read(hi-lo,always_2d=True)[:,0]
    z = abs(sosfiltfilt(sos,np.pad(x,(lo-a,b-hi),mode='reflect')))
    peaks = find_peaks(z)[0]
    y = np.zeros_like(z)
    y[peaks] = z[peaks]
    y[:20*ms] = y[-20*ms:] = 0
    picks = []
    for _ in range(13):
        p = int(y.argmax())
        assert y[p]>0
        picks.append(p)
        y[p-10*ms:p+10*ms+1] = 0
    heights = z[picks]
    assert np.allclose(heights,np.array(r['heights'].split(),float),atol=0,rtol=1e-10)
    times = np.array(picks)-20*ms
    assert list(times)==list(map(int,r['picks'].split()))
    k = int(r['gap'])
    rms = np.array([np.sqrt(np.mean(z[p-15*ms:p-5*ms]**2)) for p in picks[k:]])
    ratios = np.divide(heights[k:],rms,out=np.zeros_like(rms),where=rms>0)
    idx = np.lexsort((times[k:],-ratios))[0]
    return times,k,k+idx,int((rms==0).sum())


def measure(f,sos,r,marks,inside,outside):
    j = int(r['second'])
    t,labels = map(np.array,zip(*sorted(marks)))
    assert list(t)==list(map(int,r['targets'].split()))
    times,k,c,zero = detect(f,sos,j,r)
    d = abs(times[:,None]-t)
    best = (d<=f.samplerate//500)&(d==d.min(axis=1,keepdims=True))
    assert max(best.sum(0))<=1
    weights = best/np.maximum(best.sum(1,keepdims=True),1)
    target = best.any(axis=1)
    initial = int(target[:k].sum())
    n = len(t)
    info = dict(panel=r['panel'],file=r['file'],day=r['day'],second=j,count=n,k=k,
                height_rank=k+1,contrast_rank=c+1,height_sample=times[k],contrast_sample=times[c],
                n=1,zero=zero,same=int(k==c),before_full=int(initial==n),before_excess=k-initial)
    for name,i in [('height',k),('contrast',c)]:
        hit = int(target[i])
        total = initial+hit
        info.update({name+'_hit':hit,name+'_unmatched':1-hit,name+'_full':int(total==n),
                     name+'_new':int(initial<n and total==n),name+'_excess':k+1-total,
                     name+'_exact':int(total==n==k+1)})
    key = r['file'],r['second']
    paired = key in inside and inside[key]['tie']=='0'
    held = paired and int(outside[key]['minimum'])>=2 and outside[key]['reverse']!=''
    for mode,ok in [('in',paired),('out',held)]:
        values = []
        if ok:
            quiet = 'high' if mode=='out' and outside[key]['reverse']=='1' else 'low'
            low = labels==int(inside[key][quiet+'_row'])
            assert 0<low.sum()<n
            for role,mask in [('low',low),('high',~low)]:
                values.extend(weights[i,mask].sum() for i in [k,c])
        else:
            values = [0.]*4
        a,b,u,v = values
        info.update({mode+'_n':int(ok),mode+'_height_low':a,mode+'_contrast_low':b,
                     mode+'_height_high':u,mode+'_contrast_high':v,
                     mode+'_wins':int(b>a),mode+'_losses':int(b<a)})
    return info


def collect():
    inside = lookup(internal,'7c98d030ce48b33a3d196c2066d57ebac6ffb79e7ad11eb4d16e9ee6d0442045')
    outside = lookup(external,'71b3def074cd9fd8b2e960621822dc4250268e47a7e5644afa70c291bf5a7e9e')
    groups = defaultdict(list)
    for r in lookup(table,'31ad58ae20c3e3bc0dee35c00caa2697a3740bc2677747f2e2e8036bd5682057').values():
        groups[r['panel'],r['file']].append(r)
    for (panel,name),rows in groups.items():
        ext = 'wav' if panel=='Remote' else 'flac'
        rel, = [k for k in manifest if k.lower()==f'{panel}/{name}.{ext}'.lower()]
        with sf.SoundFile(root/rel) as f:
            assert f.samplerate==(96000 if panel=='Remote' else 60000) and f.subtype=='PCM_16'
            annotation = rows_for_file(panel,name,f.samplerate)
            sos = butter(4,[3000,20000],fs=f.samplerate,btype='bandpass',output='sos')
            for r in rows:
                yield measure(f,sos,r,annotation[int(r['second'])],inside,outside)


def summarize(rows):
    for panel in ['Remote','S04']:
        data = [r for r in rows if r['panel']==panel]
        subsets = [('all','',data)]
        for attr in ['file','day']:
            for key in sorted({r[attr] for r in data}):
                subsets.append((attr,key,[r for r in data if r[attr]==key]))
                if attr=='day':
                    subsets.append(('drop_day',key,[r for r in data if r[attr]!=key]))
        for scope,key,sub in subsets:
            fields = list(rows[0])[10:]
            yield dict(panel=panel,scope=scope,key=key,**{k:sum(r[k] for r in sub) for k in fields})


def save(kind,rows):
    with (here/f'id-slotreview-{kind}.csv').open('w') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


rows = list(collect())
assert len(rows)==2657
save('seconds',rows)
save('summary',list(summarize(rows)))
