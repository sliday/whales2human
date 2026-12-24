"""T-2255. Predict complete worksheet sets from the seventh and eighth heights."""
from collections import defaultdict
import csv
from hashlib import file_digest
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import minimize
from scipy.signal import butter, find_peaks, sosfiltfilt
from scipy.special import expit
import soundfile as sf

here = Path(__file__).parent.resolve()
manifest = {}
for k in ('paired-opening','may-audio'):
    for line in (here/(k+'.sha256')).read_text().splitlines():
        if line.strip():
            digest,name = line.split(maxsplit=1)
            manifest[name] = digest


def checked(path,digest):
    with path.open('rb') as f:
        if file_digest(f,'sha256').hexdigest()!=digest:
            raise ValueError(path)
    return path


def write(key,rows):
    with (here/f'id-eighthpeak-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def parts(rows,key):
    groups = defaultdict(list)
    for r in rows:
        groups[r[key]].append(r)
    return sorted(groups.items())


def measure(x,fs,r,t):
    ms = fs//1000
    grid = 50*ms
    lo,hi = t[0]//grid*grid-45*ms,-(-t[-1]//grid)*grid+45*ms
    sos = butter(4,[3000,20000],fs=fs,btype='bandpass',output='sos')
    z = abs(sosfiltfilt(sos,x[lo:hi+1]))
    peaks = find_peaks(z)[0]
    peaks = peaks[(peaks>=20*ms)&(peaks<len(z)-20*ms)]
    picks = []
    for p in peaks[np.argsort(-z[peaks],kind='stable')]:
        if all(abs(p-q)>10*ms for q in picks):
            picks.append(p)
            if len(picks)==8:
                break
    times = np.array(sorted(picks[:7]))+lo
    assert list(times)==list(map(int,r['positions'].split()))
    matches = abs(times[:,None]-t)<=2*ms
    assert matches.sum(0).max()<=1 and matches.sum(1).max()<=1
    complete = int(matches.sum()==7)
    assert complete==int(r['complete']) and matches.sum()==int(r['marks2'])
    median = float(np.median(z))
    h7 = float(z[picks[6]])
    h8 = float(z[picks[7]]) if len(picks)>7 else 0.
    return dict(lo=lo,hi=hi,positions=' '.join(str(v+lo) for v in picks),
                median=median,h7=h7,h8=h8,ratio=h7/median if median else 0.,
                gap=float(np.log(h7/h8)) if h8 else 0.,complete=complete)


def cases(root,table):
    checked(table,'b63ee674571997588fbf9d2d5f68fcc74bbe60e3ddc31ae477d6974f2d2b4e24')
    with table.open() as f:
        rows = list(csv.DictReader(f))
    ref = {(r['panel'],r['file'],r['start']):np.array(list(map(int,r['positions'].split())))
           for r in rows if r['stage']=='reference'}
    for panel,group in parts([r for r in rows if r['stage']=='search'],'panel'):
        ext = 'wav' if panel=='Remote' else 'flac'
        for stem,batch in parts(group,'file'):
            name, = [k for k in manifest if k.lower()==f'{panel}/{stem}.{ext}'.lower()]
            x,fs = sf.read(checked(root/name,manifest[name]),always_2d=True)
            assert fs==(96000 if panel=='Remote' else 60000)
            for r in batch:
                t = ref[panel,stem,r['start']]
                features = measure(x[:,0],fs,r,t)
                yield dict(panel=panel,file=stem,day=r['day'],start=r['start'],**features,
                           confidence=float(r['p']),issued=int(r['calls']),exact=int(float(r['correct'])))


def features(rows,d):
    return np.array([[r['ratio'],r['gap']][:d] for r in rows])


def train(source,target,d):
    x = features(source,d)
    y = np.array([r['complete'] for r in source])
    mu,sd = x.mean(axis=0),x.std(axis=0)
    sd[sd==0] = 1
    z = np.column_stack((np.ones(len(x)),(x-mu)/sd))
    def objective(b):
        v = z@b
        penalty = np.r_[0,b[1:]]
        return (np.logaddexp(0,v)-y*v).sum()+b@penalty/2,z.T@(expit(v)-y)+penalty
    fit = minimize(objective,np.zeros(d+1),jac=True,method='BFGS',tol=1e-10)
    assert max(abs(fit.jac))<1e-6
    b = fit.x
    print(source[0]['panel'],'mean',mu.tolist(),'sd',sd.tolist(),'coefficients',b.tolist())
    return expit(b[0]+((features(target,d)-mu)/sd)@b[1:])


def score(source,target):
    prior = float(np.mean([r['complete'] for r in source]))
    for r,p,q in zip(target,train(source,target,1),train(source,target,2),strict=True):
        r.update(prior=prior,base=p,aug=q,base_product=p*r['confidence'],aug_product=q*r['confidence'])
    for _,rows in parts(target,'day'):
        for r in rows:
            r['uniform'] = r['issued']/2
        calls = [r for r in rows if r['issued']]
        for metric in ('confidence','base_product','aug_product'):
            for r in rows:
                r[metric+'_weight'] = 0.
            left = len(calls)/2
            for _,batch in reversed(parts(calls,metric)):
                weight = min(1.,left/len(batch))
                for r in batch:
                    r[metric+'_weight'] = weight
                left -= weight*len(batch)
            assert abs(left)<1e-10


def brier(rows,key):
    return np.mean([(r[key]-r['complete'])**2 for r in rows])


def totals(rows):
    out = dict(n=len(rows),complete=sum(r['complete'] for r in rows),
               zero_median=sum(r['median']==0 for r in rows),no_eighth=sum(r['h8']==0 for r in rows))
    for k in ('prior','base','aug'):
        out[k] = brier(rows,k)
        out[k+'_file'] = np.mean([brier(v,k) for _,v in parts(rows,'file')])
    for key in ('issued','uniform','confidence_weight','base_product_weight','aug_product_weight'):
        out[key] = sum(r[key] for r in rows)
        out[key+'_exact'] = sum(r['exact']*r[key] for r in rows)
        out[key+'_incomplete'] = sum((1-r['complete'])*r[key] for r in rows)
        out[key+'_wrong'] = sum((r['complete']-r['exact'])*r[key] for r in rows)
    return out


def summary(data):
    for panel,group in parts(data,'panel'):
        subsets = {'all':group}
        for day,batch in parts(group,'day'):
            subsets['day_'+day] = batch
            subsets['drop_'+day] = [r for r in group if r['day']!=day]
        for name,rows in subsets.items():
            t = totals(rows)
            if name=='all':
                print(panel,*t.values())
            yield dict(panel=panel,subset=name,**t)


data = list(cases(*map(Path,sys.argv[1:])))
assert len(data)==537
for panel,rows in parts(data,'panel'):
    score([r for r in data if r['panel']!=panel],rows)
print('target',*totals(data))
write('decisions',data)
write('summary',list(summary(data)))
