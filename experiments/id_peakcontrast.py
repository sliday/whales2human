"""Compare peak orders at fixed count and suppression."""
import csv
from collections import defaultdict
from hashlib import file_digest
from itertools import product
from pathlib import Path
import sys

import numpy as np
import soundfile as sf
import xlrd
from scipy.special import expit
from scipy.signal import butter, find_peaks, sosfiltfilt

here = Path(__file__).resolve().parent
root, tables = map(Path, sys.argv[1:3])
manifest = {}
for key in ['inputs', 'paired-opening', 'may-audio']:
    for line in (here / (key+'.sha256')).read_text().splitlines():
        if line.strip():
            digest, name = line.split(maxsplit=1)
            manifest[name] = digest


def checked(path, expected):
    with path.open('rb') as f:
        if file_digest(f, 'sha256').hexdigest() != expected:
            raise ValueError(path)
    return path


def read(name, digest):
    with checked(tables / name, digest).open() as f:
        return list(csv.DictReader(f))


def corpora():
    rows = read('2173-id-partitionrisk-decisions.csv', 'b0d8bbde39c0e98d58d412550f45586ab0ccf979ae8b1d7b567ab6b4db7aaf53')
    groups = defaultdict(list)
    for r in rows:
        groups[r['panel'],r['stem']].append(r)
    for (panel,stem), group in groups.items():
        remote = panel == 'Remote'
        def find(ext):
            rel, = [k for k in manifest if k.lower() == f'{panel}/{stem}.{ext}'.lower()]
            return checked(root / rel, manifest[rel])
        x, fs = sf.read(find('wav' if remote else 'flac'), always_2d=True)
        assert fs == (96000 if remote else 60000)
        sheet = xlrd.open_workbook(str(find('xls'))).sheet_by_index(0)
        labels = {}
        for i in range(0 if remote else 1,sheet.nrows):
            mark = tuple(round(v*fs) for v in sheet.row_values(i)[0 if remote else 4:]
                         if isinstance(v,(int,float)))
            labels.setdefault(mark,i)
        allmarks = sorted((t,i) for mark,i in labels.items() for t in mark)
        isolated = [(t,i) for j,(t,i) in enumerate(allmarks)
                    if (not j or t-allmarks[j-1][0]>fs//100)
                    and (j+1==len(allmarks) or allmarks[j+1][0]-t>fs//100)]
        for r in group:
            j = int(r['start'])
            t,y = map(np.array,zip(*isolated[j:j+7]))
            assert t[-1]-t[0]==int(r['span_samples']) and len(set(y))==int(r['tracks'])
            yield panel,stem,r['block'],j,r,x[:,0],fs,y,t


groups = np.array([(1,)+bits for bits in product([0,1],repeat=6) if not all(bits)])
contrast = groups-groups.mean(axis=1,keepdims=True)
contrast /= np.linalg.norm(contrast,axis=1,keepdims=True)


params = {
    'S04': (.6386461593711293, [0.5968389298186113, -0.23408584725302822, 1.622149559745255,
                                1.8069611689308562, 0.8798698807153084]),
    'Remote': (.7195215232941661, [0.7629854234119887, 0.4753491025428497, 0.9591761297153312,
                                   1.0237195151248737, 1.6080949910263154])
}


def classifiers():
    rows = read('2173-id-partitionrisk-decisions.csv','b0d8bbde39c0e98d58d412550f45586ab0ccf979ae8b1d7b567ab6b4db7aaf53')
    result = {}
    for model,(cut,b) in params.items():
        x = np.array([[float(r[key]) for key in ('spectrum','distance','gap','agree')]
                      for r in rows if r['panel']==model])
        result[model] = (cut,np.array(b),x.mean(0),x.std(0))
    return result


def partition(x):
    gain = np.sum((contrast@x)**2,axis=1)
    winners = np.flatnonzero(gain>=gain.max()-1e-10)
    fraction = gain.max()/np.sum((x-x.mean(0))**2)
    return winners,fraction,np.diff(np.sort(gain)[-2:])[0]


def describe(x,y):
    z = x-x.mean(1,keepdims=True)
    spec = abs(np.fft.rfft(z*np.hanning(z.shape[1]),axis=1))[:,30:201]
    spec /= np.linalg.norm(spec,axis=1,keepdims=True)
    wins,fraction,gap = partition(spec)
    level,_,_ = partition(np.log(z.std(axis=1,keepdims=True)))
    g = groups[wins[0]].astype(bool)
    distance = np.linalg.norm(spec[g].mean(0)-spec[~g].mean(0)) if len(wins)==1 else 0
    agree = int(len(wins)==len(level)==1 and wins[0]==level[0])
    exact = float(np.mean(np.all(groups[wins]==(y==y[0]),axis=1))) if len(set(y))==2 else 0.
    return np.array([fraction,distance,gap,agree]),wins,exact


def search(x,fs,t,audit=False):
    ms = fs//1000
    grid = 50*ms
    lo = t[0]//grid*grid-45*ms
    hi = -(-t[-1]//grid)*grid+45*ms
    assert 0<=lo<hi<len(x)
    sos = butter(4,[3000,20000],fs=fs,btype='bandpass',output='sos')
    z = abs(sosfiltfilt(sos,x[lo:hi+1]))
    peaks = find_peaks(z)[0]
    peaks = peaks[(peaks>=20*ms)&(peaks<len(z)-20*ms)]
    # Sum each 10 ms window directly to avoid cancellation in quiet gaps.
    rms_windows = np.sqrt(np.lib.stride_tricks.sliding_window_view(z*z,10*ms).mean(axis=1))
    for stage in ['height','past','mirror']:
        if stage=='height':
            scores = z[peaks]
            zero = 0
        else:
            offset = -15*ms if stage=='past' else 5*ms+1
            rms = rms_windows[peaks+offset]
            zero = int((rms==0).sum())
            scores = np.divide(z[peaks],rms,out=np.zeros_like(rms),where=rms>0)
        if audit and stage!='height':
            # Post hoc numerical check only. Never use prefix sums for selection.
            start = peaks+offset
            cs = np.r_[0.,np.cumsum(z*z)]
            w = cs[start+10*ms]-cs[start]
            index = scores.argmax()
            print(stage,len(peaks),len(find_peaks(z[20*ms:-20*ms])[0]),
                  int((w==0).sum()),zero,
                  int(((w>0)&(abs(w/(10*ms)-rms**2)>1e-4*rms**2)).sum()),
                  int(peaks[index]+lo),float(rms[index]),float(w[index]))
        ranked = peaks[np.argsort(-scores,kind='stable')]+lo
        picks = []
        for p in ranked:
            if all(abs(p-q)>10*ms for q in picks):
                picks.append(p)
                if len(picks)==7:
                    break
        picks = np.array(sorted(picks),int)
        diff = abs(picks[:,None]-t)
        assert max((diff<=4*ms).sum(0))<=1 and all((diff<=4*ms).sum(1)<=1)
        counts = [int((diff<=k*ms).sum()) for k in (1,2,4)]
        yield stage,picks,counts,zero


def classify(x,ms,t,y,model):
    cuts = x[t[:,None]+np.arange(-2*ms,8*ms)]
    clip = int(np.any(abs(cuts)>=.999))
    overlap = int(np.any(np.diff(t)<10*ms))
    if len(cuts)!=7 or np.any(np.ptp(cuts,axis=1)==0):
        return '',0,0,'',clip,overlap
    features,wins,exact = describe(cuts,y)
    cutoff,b,mu,sd = model
    p = float(expit(b[0]+((features-mu)/sd)@b[1:]))
    masks = '|'.join(''.join(map(str,groups[w])) for w in wins)
    return p,int(p>=cutoff),exact,masks,clip,overlap


def decisions(models,ref,panel,file,day,j,r,x,fs,y,t):
    train = 'Remote' if panel=='S04' else 'S04'
    k = len(set(y))
    original = int(float(r['credit'])*int(r['issued']))
    for stage,times,counts,zero in search(x,fs,t,(file,j)==('sw140b_Coda_12',85)):
        p,call,exact,masks,clip,overlap = classify(x,fs//1000,times,y,models[train])
        full = int(counts[1]==7)
        double = int(k==2)
        assert '|' not in masks and len(times)==7
        good = int(full*exact*call)
        if stage=='height':
            expected = ref[panel,file,str(j)]
            assert list(times)==list(map(int,expected['positions'].split()))
            assert (masks,call,good,full)==(expected['masks'],int(expected['calls']),
                                        int(expected['correct']),int(expected['complete']))
            assert abs(float(expected['p'])-p)<1e-10
            old_full,old_good = full,good
        yield dict(panel=panel,file=file,day=day,start=j,tracks=k,stage=stage,
                   positions=' '.join(map(str,times)),masks=masks,p=p,n=1,clip=clip,zero=zero,
                   marks1=counts[0],marks2=counts[1],marks4=counts[2],complete=full,
                   full1=int(counts[0]==7),full4=int(counts[2]==7),
                   calls=call,correct=good,errors=call-good,single=int(k==1 and call),
                   incomplete_call=(1-full)*call,refused=double*full*(1-call),
                   wrong=double*full*call-good,original=original,retained=original*good,
                   gained_set=full*(1-old_full),lost_set=old_full*(1-full),
                   gained=good*(1-old_good),lost=old_good*(1-good))


def summarize(rows):
    fields = list(rows[0])[9:]
    for panel in ['Remote','S04']:
        for stage in ['height','past','mirror']:
            data = [r for r in rows if r['panel']==panel and r['stage']==stage]
            subsets = [('all','',data)]
            for attr in ['file','day']:
                for key in sorted({r[attr] for r in data}):
                    subsets.append((attr,key,[r for r in data if r[attr]==key]))
                    subsets.append(('drop_'+attr,key,[r for r in data if r[attr]!=key]))
            for scope,key,subset in subsets:
                for kind in ['all','doubles']:
                    sub = [r for r in subset if kind=='all' or r['tracks']==2]
                    totals = {k:sum(r[k] for r in sub) for k in fields}
                    if kind=='doubles':
                        assert totals['complete']==totals['correct']+totals['wrong']+totals['refused']
                    yield dict(panel=panel,stage=stage,scope=scope,key=key,kind=kind,**totals)


def save(kind,data):
    with (here/f'id-peakcontrast-{kind}.csv').open('w') as f:
        writer = csv.DictWriter(f,fieldnames=data[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(data)


models = classifiers()
with checked(Path(sys.argv[3]),'b63ee674571997588fbf9d2d5f68fcc74bbe60e3ddc31ae477d6974f2d2b4e24').open() as f:
    ref = {(r['panel'],r['file'],r['start']):r for r in csv.DictReader(f) if r['stage']=='search'}
rows = [r for args in corpora() for r in decisions(models,ref,*args)]
assert len(rows)==3*(391+146)
save('decisions',rows)
save('summary',list(summarize(rows)))
