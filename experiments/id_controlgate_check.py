"""Recompute allocation by pairwise ranks and verify all category totals."""
import csv
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np
from scipy.signal import butter,sosfiltfilt
import soundfile as sf

here = Path(__file__).parent.resolve()
root,pairs,transfer = map(Path,sys.argv[1:])


def table(file,digest=None):
    if digest and sha256(file.read_bytes()).hexdigest()!=digest:
        raise ValueError(file.name)
    with file.open() as f:
        return list(csv.DictReader(f))


def key(r):
    return r['panel'],r['file'],r['start']


manifest = {}
for path in ('paired-opening.sha256','may-audio.sha256'):
    for line in (here/path).read_text().splitlines():
        if line.strip():
            digest,name = line.split(maxsplit=1)
            manifest[root/name] = digest
verified = set()
support = {key(r):r for r in table(pairs,'29c724b0e121a5c6119805c6c8555729571209903a22602f4f37ecc9fd67ba66')}
old = {key(r):r for r in table(transfer,'b63ee674571997588fbf9d2d5f68fcc74bbe60e3ddc31ae477d6974f2d2b4e24') if r['stage']=='search'}
rows = table(here/'id-controlgate-decisions.csv')
assert len(rows)==len(set((key(r),r['side']) for r in rows))==1068
assert {key(r) for r in rows}==set(support)
for r in rows:
    a,b = support[key(r)],old[key(r)]
    side = r['side']
    assert float(r['confidence'])==float(a[side+'_score'])
    assert r['issued']==a[side+'_issued'] and r['day']==a['day']
    if r['issued']=='0':
        assert r['status']=='held'
        continue
    if side=='control':
        assert r['status']=='unmarked'
    elif b['marks2']!='7':
        assert r['status']=='incomplete'
    else:
        assert r['status']==('exact' if float(b['correct']) else 'other')
    prefix = 'control_' if side=='control' else ''
    lo,hi = (int(a[prefix+k]) for k in ('lo','hi'))
    file, = [p for p in (root/r['panel']).glob(r['file']+'.*') if p.suffix.lower() in ('.wav','.flac')]
    if file not in verified:
        if sha256(file.read_bytes()).hexdigest()!=manifest[file]:
            raise ValueError(file.name)
        verified.add(file)
    x,rate = sf.read(file,start=lo,stop=hi+1,always_2d=True)
    amplitude = np.abs(sosfiltfilt(butter(4,[3000,20000],btype='bandpass',fs=rate,output='sos'),x[:,0]))
    weakest = min(amplitude[int(k)-lo] for k in a[side+'_positions'].split())
    assert float(r['ratio'])==weakest/np.quantile(amplitude,.5)

for r in rows:
    assert F(r['uniform'])==F(int(r['issued']),2) and r['raw']==r['issued']
    for group in ('day','file'):
        eligible = [s for s in rows if s['issued']=='1' and s['panel']==r['panel'] and s[group]==r[group]]
        for k in ('confidence','ratio'):
            weight = 0
            if r in eligible:
                scores = [float(s[k]) for s in eligible]
                score = float(r[k])
                remaining = F(len(scores),2)-sum(v>score for v in scores)
                weight = max(0,min(1,remaining/scores.count(score)))
            assert F(r[group+'_'+k])==weight

for r in table(here/'id-controlgate-summary.csv'):
    s = r['subset']
    use = [v for v in rows if v['panel']==r['panel'] and
           (s=='all' or s=='day_'+v['day'] or s=='file_'+v['file'] or
            (s.startswith('drop_') and s!='drop_'+v['day']))]
    for k in ('exact','unmarked','incomplete','other'):
        assert F(r[k])==sum(F(v[r['method']]) for v in use if v['status']==k)
    assert F(r['inexact'])==F(r['incomplete'])+F(r['other'])
    assert F(r['retained'])==sum(F(v[r['method']]) for v in use)
assert sum(int(r['issued']) for r in rows)==475
print('Verified all 475 issued peak ratios, 1068 allocations and all category totals.')
