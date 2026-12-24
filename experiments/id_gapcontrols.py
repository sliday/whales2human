"""T-2261. Frozen completeness products under mixed day and file budgets."""
from collections import defaultdict
import csv
from fractions import Fraction
from hashlib import file_digest
from pathlib import Path
import sys
import numpy as np
from scipy.special import expit
from scipy.signal import butter, find_peaks, sosfiltfilt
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


def read(path,digest):
    with checked(path,digest).open() as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-gapcontrols-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def parts(rows,key):
    groups = defaultdict(list)
    for r in rows:
        groups[r[key]].append(r)
    return sorted(groups.items())


def measure(x,fs,r,side):
    prefix = 'control_' if side=='control' else ''
    lo,hi = [int(r[prefix+k]) for k in ('lo','hi')]
    ms = fs//1000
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
    assert len(picks)>=7 and sorted(p+lo for p in picks[:7])==list(map(int,r[side+'_positions'].split()))
    median = float(np.median(z))
    minimum = float(z[picks[6]])
    eighth = float(z[picks[7]]) if len(picks)>7 else 0.
    ratio = minimum/median if median else 0.
    return dict(minimum=minimum,median=median,ratio=ratio,eighth=eighth,
                gap=np.log(minimum/eighth) if eighth else 0.)


coeff = {
    'S04': [0.6180811872754011,0.699477925166788,1.867887095661617],
    'Remote': [-0.5679232173181189,0.15775078344770346,1.6506594935255514]
}


def model(target,train):
    source = 'S04' if target=='Remote' else 'Remote'
    src = [r for r in train if r['panel']==source]
    x = np.array([[float(r[k]) for k in ('ratio','gap')] for r in src])
    mu,sd = x.mean(axis=0),x.std(axis=0)
    y = np.array([int(r['complete']) for r in src])
    z = np.column_stack((np.ones(len(x)),(x[:,1]-mu[1])/sd[1]))
    d = np.zeros(2)
    reg = np.diag([0,1])
    for _ in range(50):
        p = expit(z@d)
        grad = z.T@(p-y)+reg@d
        if max(abs(grad))<1e-10:
            break
        d -= np.linalg.solve(z.T@((p*(1-p))[:,None]*z)+reg,grad)
    assert max(abs(grad))<1e-10
    b = coeff[source]

    def predict(r):
        a,g = (np.array([float(r['ratio']),float(r['gap'])])-mu)/sd
        return float(expit(b[0]+b[1]*a+b[2]*g)),float(expit(d[0]+d[1]*g))

    for r in train:
        if r['panel']==target:
            u,v = predict(r)
            assert abs(float(r['aug'])-u)<1e-10 and abs(float(r['gap_only'])-v)<1e-10
    return predict


def cases(root,pair_path,baseline,training):
    pairs = read(pair_path,'29c724b0e121a5c6119805c6c8555729571209903a22602f4f37ecc9fd67ba66')
    old = read(baseline,'cdb1a6d33acb7b3018eb50b4b43c6d20f932267f76eb99550a033e56d5cd2da7')
    base = {(r['panel'],r['file'],r['start'],r['side']):r for r in old}
    train = read(training,'0fb6bf0b547ca2dda458560f86b0dc8067c8177c58c3e0571d1f4bbf4c392096')
    target = {(r['panel'],r['file'],r['start']):r for r in train}
    for panel,group in parts(pairs,'panel'):
        predict = model(panel,train)
        ext,cut = ('wav',.6386461593711293) if panel=='Remote' else ('flac',.7195215232941661)
        for stem,batch in parts(group,'file'):
            name, = [k for k in manifest if k.lower()==f'{panel}/{stem}.{ext}'.lower()]
            x,fs = sf.read(checked(root/name,manifest[name]),always_2d=True)
            assert fs==(96000 if panel=='Remote' else 60000)
            for r in batch:
                for side in ('original','control'):
                    confidence = float(r[side+'_score'])
                    issued = int(r[side+'_issued'])
                    assert (confidence>=cut)==bool(issued)
                    metrics = measure(x[:,0],fs,r,side)
                    b = base[panel,stem,r['start'],side]
                    assert int(b['issued'])==issued and float(b['confidence'])==confidence
                    assert abs(float(b['ratio'])-metrics['ratio'])<1e-8
                    aug,gap = predict(metrics)
                    if side=='original':
                        a = target[panel,stem,r['start']]
                        assert abs(float(a['aug'])-aug)<1e-10 and abs(float(a['gap_only'])-gap)<1e-10
                    yield dict(panel=panel,file=stem,day=r['day'],start=r['start'],side=side,
                               issued=issued,status=b['status'],confidence=confidence,**metrics,
                               aug=aug,gap_only=gap,product=confidence*aug,simple=confidence*gap)


def allocate(group):
    for r in group:
        r.update(raw=r['issued'],uniform=Fraction(r['issued'],2))
    for field in ('day','file'):
        for _,batch in parts(group,field):
            for method in ('ratio','confidence','product','simple'):
                key = field+'_'+method
                for r in batch:
                    r[key] = 0
                calls = [r for r in batch if r['issued']]
                left = Fraction(len(calls),2)
                for _,ties in reversed(parts(calls,method)):
                    weight = min(1,left/len(ties))
                    for r in ties:
                        r[key] = weight
                    left -= weight*len(ties)
                assert left==0


def summary(data):
    for panel,group in parts(data,'panel'):
        subsets = {'all':group}
        for field in ('day','file'):
            for value,batch in parts(group,field):
                subsets[field+'_'+value] = batch
                if field=='day':
                    subsets['drop_'+value] = [r for r in group if r[field]!=value]
        for key,batch in subsets.items():
            for method in ('raw','uniform','day_ratio','day_confidence','day_product','day_simple','file_ratio','file_confidence','file_product','file_simple'):
                counts = {k:sum(r[method] for r in batch if r['status']==k)
                          for k in ('unmarked','exact','incomplete','other')}
                out = dict(panel=panel,subset=key,method=method,pairs=len(batch)//2,
                           original_holds=sum(not r['issued'] and r['side']=='original' for r in batch),
                           control_holds=sum(not r['issued'] and r['side']=='control' for r in batch),
                           retained=sum(counts.values()),**counts,
                           inexact=counts['incomplete']+counts['other'])
                originals = out['retained']-out['unmarked']
                out['share'] = round(float(out['exact']/originals),6) if originals else ''
                if key=='all':
                    print(*out.values())
                yield out


data = list(cases(*map(Path,sys.argv[1:])))
assert len(data)==1068
for _,group in parts(data,'panel'):
    allocate(group)
print('no eighth',sum(r['eighth']==0 for r in data))
print('zero medians',sum(r['median']==0 for r in data))
print('panel subset method pairs original_holds control_holds retained unmarked exact incomplete other inexact share')
write('decisions',data)
write('summary',list(summary(data)))
