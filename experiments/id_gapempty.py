"""Cross-panel worksheet presence prediction on every full second."""
from collections import Counter
import csv
from hashlib import file_digest
from pathlib import Path
import re
import sys

import numpy as np
from scipy.signal import butter, find_peaks, sosfiltfilt
from scipy.optimize import minimize
from scipy.special import expit
import soundfile as sf
import xlrd


root = Path(sys.argv[1])
here = Path(__file__).resolve().parent
manifest = {}
for k in ('paired-opening','inputs','may-audio'):
    for line in (here/(k+'.sha256')).read_text().splitlines():
        if line.strip():
            digest,name = line.split(maxsplit=1)
            if name.startswith(('S04/','Remote/')):
                manifest[name] = digest

march = {70:1,86:2,104:3,109:4,116:4,157:7,184:10,192:10,205:13,221:13,225:13,232:15}


def group(name):
    if name.startswith("sw"):
        return "2018-05-20" if name.startswith("sw140") else "2018-05-23"
    if name=="CETI22-027":
        return "2022-07-09"
    if name[-1].isdigit() and int(name[-3:]) in march:
        return f"2023-03-{march[int(name[-3:])]:02}"
    return re.sub("[a-z]$","",name)


def inputs(panel):
    remote = panel=='Remote'
    ext = 'wav' if remote else 'flac'
    seen = set()
    for name in sorted(manifest):
        if not name.startswith(panel+'/') or not name.endswith('.xls'):
            continue
        with (root/name).open('rb') as f:
            if file_digest(f,'sha256').hexdigest()!=manifest[name]:
                raise ValueError(name)
        stem = Path(name).stem
        path, = [k for k in manifest if k.lower()==f'{panel}/{stem}.{ext}'.lower()]
        assert manifest[path] not in seen
        seen.add(manifest[path])
        sheet = xlrd.open_workbook(str(root/name)).sheet_by_index(0)
        with sf.SoundFile(root/path) as f:
            fs = f.samplerate
            assert fs==(96000 if remote else 60000) and f.subtype=='PCM_16'
            rows = {tuple(round(v*fs) for v in sheet.row_values(i)[0 if remote else 4:]
                          if isinstance(v,(int,float))) for i in range(0 if remote else 1,sheet.nrows)}
            marks = np.array(sorted(q for row in rows for q in row),int)
            assert all((marks>=0)&(marks<len(f)))
            seconds = len(f)//fs
            ids = np.searchsorted(marks,np.arange(seconds+1)*fs)
            n = np.diff(ids)
            audit.append(dict(panel=panel,file=stem,day=group(stem),seconds=seconds,
                              empty=int((n==0).sum()),large=int((n>12).sum()),
                              large_marks=int(n[n>12].sum()),tail_samples=len(f)%fs,
                              tail_marks=len(marks)-ids[-1],eligible=int(((n>0)&(n<=12)).sum())))
            sos = butter(4,[3000,20000],fs=fs,btype='bandpass',output='sos')
            for j in range(seconds):
                t = marks[ids[j]:ids[j+1]]-j*fs
                yield dict(panel=panel,file=stem,day=group(stem),second=j),t,f,sos
    assert len(seen)==(33 if remote else 27)


def detect(f,sos,j):
    fs = f.samplerate
    margin = fs//50
    start,end = j*fs-margin,(j+1)*fs+margin
    lo,hi = max(start,0),min(end,len(f))
    f.seek(int(lo))
    audio = f.read(int(hi-lo),always_2d=True)[:,0]
    x = np.pad(audio,(lo-start,end-hi),mode='reflect')
    assert len(x)==fs+2*margin
    z = abs(sosfiltfilt(sos,x))
    peaks = find_peaks(z)[0]
    peaks = peaks[(peaks>=margin)&(peaks<fs+margin)]
    picks = []
    for p in peaks[np.argsort(-z[peaks],kind='stable')]:
        if all(abs(p-q)>fs//100 for q in picks):
            picks.append(p)
            if len(picks)==13:
                break
    h = z[np.array(picks,int)]
    gaps = np.zeros(12)
    good = np.flatnonzero(h[1:]>0)
    gaps[good] = np.log(h[good]/h[good+1])
    flag = int(abs(x[margin:-margin]).max()>=.999)
    median = float(np.median(z))
    contrast = float(np.log1p(h[0]/median)) if len(h) and median>0 else 0.
    return np.array(picks,int)-margin,dict(clip=flag,short=int(len(picks)<13),zero=int(median==0),
                no_peak=int(not picks),gap=float(gaps.max()),contrast=contrast)


def data():
    ref = Path(sys.argv[2])
    with ref.open('rb') as f:
        if file_digest(f,'sha256').hexdigest()!='31ad58ae20c3e3bc0dee35c00caa2697a3740bc2677747f2e2e8036bd5682057':
            raise ValueError(ref)
    with ref.open() as f:
        prior = {(r['panel'],r['file'],int(r['second'])):r for r in csv.DictReader(f)}
    for panel in ['Remote','S04']:
        for meta,t,f,sos in inputs(panel):
            positions,features = detect(f,sos,meta['second'])
            if 1<=len(t)<=12:
                row = prior.pop((panel,meta['file'],meta['second']))
                assert list(t)==list(map(int,row['targets'].split()))
                assert list(positions)==list(map(int,row['picks'].split()))
            yield dict(**meta,count=len(t),present=int(len(t)>0),**features)
    assert not prior


def predict(source,test,features):
    x = np.array([[r[k] for k in features] for r in source])
    y = np.array([r['present'] for r in source])
    mu,sd = x.mean(axis=0),x.std(axis=0)
    sd[sd==0] = 1
    design = np.column_stack([np.ones(len(y)),(x-mu)/sd])

    def loss(b):
        z = design@b
        return np.logaddexp(0,z).sum()-y@z+.5*b[1:]@b[1:],design.T@(expit(z)-y)+np.r_[0,b[1:]]

    result = minimize(loss,np.zeros(design.shape[1]),method='BFGS',jac=True,tol=1e-8)
    assert abs(result.jac).max()<1e-5
    new = np.array([[r[k] for k in features] for r in test])
    print(source[0]['panel'],features,'mean',mu,'SD',sd,'intercept and slopes',result.x)
    return expit(result.x[0]+((new-mu)/sd)@result.x[1:])


models = dict(gap_only=['gap'],contrast_only=['contrast'],both=['gap','contrast'])


def summarize(rows):
    for panel in ('Remote','S04'):
        group = [r for r in rows if r['panel']==panel]
        subsets = [('all','',group)]
        for attr in ('file','day','clip'):
            if attr!='clip':
                subsets.append(('equal_'+attr,'',group))
            for value in sorted({r[attr] for r in group}):
                subsets.append((attr,value,[r for r in group if r[attr]==value]))
                if attr=='day':
                    subsets.append(('drop_day',value,[r for r in group if r[attr]!=value]))
        subsets += [('count','0',[r for r in group if not r['present']]),
                    ('count','1-12',[r for r in group if 1<=r['count']<=12]),
                    ('count','13+',[r for r in group if r['count']>12])]
        for scope,key,subset in subsets:
            n = len(subset)
            w = np.ones(n)
            if scope.startswith('equal_'):
                k = scope[6:]
                freq = Counter(r[k] for r in subset)
                w = np.array([1/freq[r[k]] for r in subset])
            y = np.array([r['present'] for r in subset],bool)
            for model in ['prior',*models]:
                p = np.array([r[model] for r in subset])
                alert = p>=.5
                yield dict(panel=panel,scope=scope,key=key,model=model,n=n,positive=sum(map(int,y)),
                           hits=int(alert[y].sum()),unmarked_alerts=int(alert[~y].sum()),
                           brier=np.average((p-y)**2,weights=w),
                           sensitivity=np.average(alert[y],weights=w[y]) if y.any() else '',
                           unmarked_rate=np.average(alert[~y],weights=w[~y]) if (~y).any() else '')


def save(kind,rows):
    with (here/f'id-gapempty-{kind}.csv').open('w') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


audit = []
rows = list(data())
assert Counter(r['panel'] for r in rows)=={'Remote':3702,'S04':3712}
for panel in ('Remote','S04'):
    source = [r for r in rows if r['panel']!=panel]
    test = [r for r in rows if r['panel']==panel]
    prevalence = sum(r['present'] for r in source)/len(source)
    for r in test:
        r['prior'] = prevalence
    for model,features in models.items():
        for r,p in zip(test,predict(source,test,features),strict=True):
            r[model] = float(p)
save('decisions',rows)
save('summary',list(summarize(rows)))
