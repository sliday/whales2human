"""Recount peaks by masking and probabilities by Newton steps."""
import csv
from hashlib import file_digest
from pathlib import Path
import sys
import numpy as np
from scipy.signal import butter,find_peaks,sosfiltfilt
from scipy.special import expit
import soundfile as sf

here = Path(__file__).parent.resolve()
root = Path(sys.argv[1])
with (here/'id-eighthpeak-decisions.csv').open() as f:
    rows = list(csv.DictReader(f))

verified = set()
manifest = {}
for k in ('paired-opening','may-audio'):
    for line in (here/(k+'.sha256')).read_text().splitlines():
        if line.strip():
            digest,name = line.split(maxsplit=1)
            manifest[root/name] = digest

for r in rows:
    file, = [f for f in manifest if f.stem==r['file'] and f.suffix.lower() in ('.wav','.flac')]
    if file not in verified:
        with file.open('rb') as f:
            if file_digest(f,'sha256').hexdigest()!=manifest[file]:
                raise ValueError(file.name)
        verified.add(file)
    lo,hi = int(r['lo']),int(r['hi'])
    x,fs = sf.read(file,start=lo,stop=hi+1,always_2d=True)
    y = abs(sosfiltfilt(butter(4,(3000,20000),btype='bandpass',fs=fs,output='sos'),x[:,0]))
    w = fs//100
    available = np.zeros(len(y),bool)
    available[find_peaks(y)[0]] = True
    available[:2*w] = available[-2*w:] = False
    picks = []
    for _ in range(8):
        if not available.any():
            break
        k = np.argmax(np.where(available,y,-np.inf))
        picks.append(k)
        available[k-w:k+w+1] = False
    assert [k+lo for k in picks]==list(map(int,r['positions'].split()))
    assert np.isclose(y[picks[6]]/np.quantile(y,.5),float(r['ratio']),rtol=1e-12)
    assert np.isclose(np.log(y[picks[6]])-np.log(y[picks[7]]),float(r['gap']),atol=1e-12)

for panel in ('Remote','S04'):
    test = np.array([r['panel']==panel for r in rows])
    truth = np.array([int(r['complete']) for r in rows])
    for key,features in [('base',['ratio']),('aug',['ratio','gap'])]:
        x = np.array([[float(r[k]) for k in features] for r in rows])
        z = np.column_stack((np.ones(len(rows)),(x-x[~test].mean(0))/x[~test].std(0)))
        train = z[~test]
        b = np.zeros(z.shape[1])
        penalty = np.eye(len(b))
        penalty[0,0] = 0
        for _ in range(30):
            p = expit(train@b)
            grad = train.T@(p-truth[~test])+penalty@b
            h = train.T@((p*(1-p))[:,None]*train)+penalty
            b -= np.linalg.solve(h,grad)
            if np.linalg.norm(grad)<1e-10:
                break
        assert np.linalg.norm(grad)<1e-10
        diff = abs(expit(z[test]@b)-np.array([float(r[key]) for r in rows if r['panel']==panel]))
        print(panel,key,'max difference below 1e-7',diff.max()<1e-7)
        assert diff.max()<1e-7
    calls = [r for r in rows if r['panel']==panel and int(r['issued'])]
    for r in calls:
        for key in ('confidence','base_product','aug_product'):
            ranks = [float(s[key]) for s in calls if s['day']==r['day']]
            score = float(r[key])
            share = (len(ranks)/2-sum(q>score for q in ranks))/ranks.count(score)
            assert float(r[key+'_weight'])==max(0,min(1,share))
print('Checked all peak sequences and matched daily budgets.')
