"""Transfer fixed neighboring-gap models at the seven-pick boundary."""
import csv
from collections import defaultdict
from hashlib import file_digest
from pathlib import Path
import sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, find_peaks, sosfiltfilt
from scipy.optimize import minimize
from scipy.special import expit

here = Path(__file__).resolve().parent
root, table, eight, controls = map(Path, sys.argv[1:])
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



def measure(x,fs,r,t):
    ms = fs//1000
    grid = 50*ms
    lo = t[0]//grid*grid-45*ms
    hi = -(-t[-1]//grid)*grid+45*ms
    sos = butter(4,[3000,20000],fs=fs,btype='bandpass',output='sos')
    z = abs(sosfiltfilt(sos,x[lo:hi+1]))
    peaks = find_peaks(z)[0]
    peaks = peaks[(peaks>=20*ms)&(peaks<len(z)-20*ms)]
    picks = []
    for p in peaks[np.argsort(-z[peaks],kind='stable')]:
        if all(abs(p-q)>10*ms for q in picks):
            picks.append(p)
            if len(picks)==9:
                break
    assert len(picks)==9 and z[picks[-1]]>0
    positions = np.array(picks)+lo
    assert list(positions[:8])==list(map(int,r['positions'].split()))
    matches = abs(positions[:7,None]-t)<=2*ms
    assert max(matches.sum(0))<=1 and max(matches.sum(1))<=1
    complete = int(matches.sum()==7)
    assert complete==int(r['complete'])
    h6,h7,h8,h9 = z[picks[5:]]
    gaps = np.log(np.array([h6/h7,h7/h8,h8/h9]))
    median = np.median(z)
    ratio = h7/median if median else 0.
    assert abs(ratio-float(r['ratio']))<1e-8 and abs(gaps[1]-float(r['gap']))<1e-10
    return dict(panel=r['panel'],file=r['file'],day=r['day'],start=r['start'],
                positions=' '.join(map(str,positions)),complete=complete,
                h6=h6,h7=h7,h8=h8,h9=h9,ratio=ratio,g67=gaps[0],g78=gaps[1],g89=gaps[2])


def key(r):
    return r['panel'],r['file'],r['start']


def windows():
    with checked(table,'b63ee674571997588fbf9d2d5f68fcc74bbe60e3ddc31ae477d6974f2d2b4e24').open() as f:
        targets = {key(r):np.array(r['positions'].split(),int)
                   for r in csv.DictReader(f) if r['stage']=='reference'}
    groups = defaultdict(list)
    with checked(eight,'8abe0479ebacd650bde3ce01fa6d8971b8360dcd8298b067c5c771c8a190157e').open() as f:
        for r in csv.DictReader(f):
            groups[r['panel'],r['file']].append(r)
    for (panel,name),rows in groups.items():
        ext = 'wav' if panel=='Remote' else 'flac'
        rel, = [k for k in manifest if k.lower()==f'{panel}/{name}.{ext}'.lower()]
        audio,fs = sf.read(checked(root/rel,manifest[rel]),always_2d=True)
        for r in rows:
            yield measure(audio[:,0],fs,r,targets[key(r)])


models = dict(contrast=['ratio'],gap67=['g67'],gap78=['g78'],gap89=['g89'],
              both67=['ratio','g67'],both78=['ratio','g78'],both89=['ratio','g89'])


def predict(source,test,features):
    x = np.array([[r[k] for k in features] for r in source])
    y = np.array([r['complete'] for r in source])
    mu,sd = x.mean(axis=0),x.std(axis=0)
    sd[sd==0] = 1
    design = np.column_stack([np.ones(len(y)),(x-mu)/sd])

    def loss(b):
        z = design@b
        return np.logaddexp(0,z).sum()-y@z+.5*b[1:]@b[1:],design.T@(expit(z)-y)+np.r_[0,b[1:]]

    result = minimize(loss,np.zeros(design.shape[1]),method='BFGS',jac=True,tol=1e-9)
    assert abs(result.jac).max()<1e-6
    new = np.array([[r[k] for k in features] for r in test])
    return expit(result.x[0]+((new-mu)/sd)@result.x[1:])


def summarize(rows):
    for panel in ['Remote','S04']:
        sub = [r for r in rows if r['panel']==panel]
        subsets = [('all','',sub)]
        for attr in ['file','day']:
            subsets.append(('equal_'+attr,'',sub))
            for value in sorted({r[attr] for r in sub}):
                subsets.extend([(attr,value,[r for r in sub if r[attr]==value]),
                                ('drop_'+attr,value,[r for r in sub if r[attr]!=value])])
        for scope,value,group in subsets:
            w = np.ones(len(group))
            if scope.startswith('equal_'):
                k = scope[6:]
                w = np.array([1/sum(v[k]==r[k] for v in group) for r in group])
            info = dict(panel=panel,scope=scope,key=value,n=len(group),complete=sum(r['complete'] for r in group))
            for col in ['prior',*models]:
                info[col] = np.average([(r[col]-r['complete'])**2 for r in group],weights=w)
            yield info


def save(kind,rows):
    with (here/f'id-gapplacebo-{kind}.csv').open('w') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


rows = list(windows())
assert len(rows)==len(set(map(key,rows)))==537
with checked(controls,'0fb6bf0b547ca2dda458560f86b0dc8067c8177c58c3e0571d1f4bbf4c392096').open() as f:
    replay = {key(r):r for r in csv.DictReader(f)}
for panel in ['Remote','S04']:
    source = [r for r in rows if r['panel']!=panel]
    test = [r for r in rows if r['panel']==panel]
    for r in test:
        r['prior'] = sum(v['complete'] for v in source)/len(source)
    for name,features in models.items():
        for r,p in zip(test,predict(source,test,features),strict=True):
            r[name] = p
    for name,old in [('contrast','base'),('gap78','gap_only'),('both78','aug')]:
        assert max(abs(r[name]-float(replay[key(r)][old])) for r in test)<1e-6
save('decisions',rows)
save('summary',list(summarize(rows)))
