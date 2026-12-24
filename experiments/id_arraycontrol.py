"""Within-recording side cuts around frozen #2187 events."""
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import csv
import sys

import numpy as np
from scipy import signal
import soundfile as sf

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
fs = 16000
n = fs * 15
band = signal.butter(4, (2000,7500), btype='bandpass', fs=fs, output='sos')
lowpass = signal.butter(4, 1000, btype='lowpass', fs=fs, output='sos')


def check(path, digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(f'Unexpected SHA-256 for {path.name}')


check(root/'marks.csv','49dbaee7947871d3cac8b937578d8ec59dd616494d4ae4b8bc791c8508a3fb02')
check(root/'prefixes.sha256','41b8789778742a6a3cde2d04a0e2317953d9f4626df4505d71afb7c8b650084a')
hashes = dict(line.split() for line in (root/'prefixes.sha256').read_text().splitlines())
with (root/'marks.csv').open() as f:
    marks = list(csv.DictReader(f))
assert len(marks)==366 and sum(int(r['early']) for r in marks)==183


def save(name,rows):
    with (here/f'id-arraycontrol-{name}.csv').open('w') as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def features(x,t):
    a = x[t-64:t+64,0]
    b = np.lib.stride_tricks.sliding_window_view(x[t-72:t+72,1],128)
    rho = (b@a)/np.maximum(1e-20,np.linalg.norm(a)*np.linalg.norm(b,axis=1))
    return int(rho.argmax())-8,float(rho.max()),float(np.log(np.sqrt(np.mean(a*a))))


def score(y,train,test,x,z):
    medians = [np.median(x[train & (y==i)]) for i in [0,1]]
    delta = abs(z[test]-medians[1])-abs(z[test]-medians[0])
    hits = (1+(1-2*y[test])*np.sign(delta))/2
    balanced = np.mean([hits[y[test]==i].mean() for i in [0,1]])
    return hits,float(balanced)


def correlation(a,b):
    return float(np.corrcoef(a,b)[0,1])


outputs,channels,results = [],[],[]
dates = {}
for name in sorted(set(r['file'] for r in marks)):
    d = name[8:16]
    path = root/(name+'.prefix')
    check(path,hashes[name])
    with sf.SoundFile(path) as audio:
        assert audio.samplerate==fs and audio.channels==4 and audio.format=='FLAC'
        raw = audio.read(n)
    assert len(raw)==n
    x = signal.sosfiltfilt(band,raw,axis=0)
    lo = signal.sosfiltfilt(lowpass,raw,axis=0)
    for i,j in combinations(range(4),2):
        sweep = [correlation(x[8:-8,i],x[8+k:n-8+k,j]) for k in range(-8,9)]
        peak = int(np.argmax(np.abs(sweep)))
        channels.append(dict(day=d,device=name[:7],i=i+1,j=j+1,
                             equal=int(np.array_equal(raw[:,i],raw[:,j])),
                             raw=correlation(raw[:,i],raw[:,j]),low=correlation(lo[:,i],lo[:,j]),
                             band=correlation(x[:,i],x[:,j]),best_lag=peak-8,best=sweep[peak]))
    envelope = abs(signal.hilbert(x[:,0]))
    threshold = 10**.6*np.repeat(np.median(envelope.reshape(-1,fs),axis=1),fs)
    rows = [r for r in marks if r['file']==name]
    t,y,early = [np.array([int(r[k]) for r in rows]) for k in ('sample','group','early')]
    early = early.astype(bool)
    assert np.all(early==(t<n//2))
    assert np.min(np.diff(t))>=480 and min(t.min(),n-t.max(),min(abs(t-n//2)))>=232
    dates[d] = {}
    for shift in (0,-160,160):
        a,b = [np.array([features(x[:,i:i+2],z) for z in t+shift]).T for i in (0,2)]
        if shift==0:
            baseline = b[0]
            for k,values in zip(('lag12','rho12','lag34','rho34','log_rms3'),(*a[:2],*b)):
                np.testing.assert_allclose(values,[float(r[k]) for r in rows],atol=1e-12,rtol=0)
        quiet = np.array([np.all(envelope[z-72:z+72]<threshold[z-72:z+72]) for z in t+shift])
        features_to_test = {'delay':(b[0],b[0]),'level':(b[2],b[2]),'first':(a[0],a[0]),
                            'cross':(baseline,b[0]),'peak':(baseline,baseline)}
        derived = {'quiet_'+key:np.full(len(t),'',dtype=object) for key in features_to_test}
        for label,valid in [('all',np.ones(len(t),dtype=bool)),('quiet',quiet)]:
            if shift==0 and label=='quiet':
                continue
            train,test = early & valid,~early & valid
            counts = {f'{phase}{k}':int(np.sum(mask & (y==k)))
                      for k in (0,1) for phase,mask in [('early',train),('late',test)]}
            summary = dict(day=d,device=name[:7],shift=shift,sample=label,**counts)
            summary['strong12'] = int(np.sum((a[1]>=.6)&valid))
            summary['strong34'] = int(np.sum((b[1]>=.6)&valid))
            for key,(u,v) in features_to_test.items():
                values = np.full(len(t),'',dtype=object)
                summary[key] = ''
                if min(counts.values())>=2:
                    credit,balanced = score(y,train,test,u,v)
                    summary[key] = balanced
                    values[test]=credit
                    if shift==0 and key in ('delay','level'):
                        assert np.array_equal(credit,[float(r[key+'_credit']) for r in rows if r['early']=='0'])
                derived[label+'_'+key] = values
            results.append(summary)
            if label=='all':
                dates[d][shift] = summary['delay']
        for idx,z in enumerate(t):
            outputs.append(dict(day=d,device=name[:7],sample=z,shift=shift,group=y[idx],
                                early=int(early[idx]),quiet=int(quiet[idx]),lag12=int(a[0,idx]),
                                rho12=a[1,idx],lag34=int(b[0,idx]),rho34=b[1,idx],log_rms3=b[2,idx],
                                **{k:v[idx] for k,v in derived.items()}))
save('windows',outputs)
save('groups',results)
save('channels',channels)

print('day shift sample n strong12 strong34 lag34 level3 lag12 cross peak')
for r in results:
    size = sum(r[k] for k in ('early0','late0','early1','late1'))
    print(r['day'],r['shift'],r['sample'],size,r['strong12'],r['strong34'],
          *[round(r[key],6) if r[key]!='' else 'NA' for key in ('delay','level','first','cross','peak')])
print('max absolute raw low band best_shifted and exact duplicates')
for d in dates:
    subset = [r for r in channels if r['day']==d]
    print(d,*[round(max(abs(r[k]) for r in subset),6) for k in ('raw','low','band','best')],
          sum(r['equal'] for r in subset))
print('peak before after peak-before peak-after')
values = {d:np.array([v[shift] for shift in (0,-160,160)]) for d,v in dates.items()}
july = ['20200703','20200704']
rest = [v for d,v in values.items() if d not in july]
julymean = np.mean([values[d] for d in july],axis=0)
groups = {'overall':list(values.values()),'July': [julymean], 'without_July':rest,
          'July_one_block':rest+[julymean]}
for device in ['AMAR384','AMAR705']:
    groups[device] = [values[r['day']] for r in results if r['shift']==0 and r['device']==device]
for d in dates:
    groups['omit_'+d] = [v for k,v in values.items() if k!=d]
for key,array in groups.items():
    mean = np.mean(array,axis=0)
    print(key,*[round(float(a),6) for a in [*mean,*(mean[0]-mean[1:])]])
