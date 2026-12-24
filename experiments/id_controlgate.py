"""T-2253. Compare two post-selection screens under identical day budgets."""
from collections import defaultdict
import csv
from fractions import Fraction
from hashlib import file_digest
from pathlib import Path
import sys
import numpy as np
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
    with (here/f'id-controlgate-{key}.csv').open('w',newline='') as f:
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
            if len(picks)==7:
                break
    assert len(picks)==7 and sorted(p+lo for p in picks)==list(map(int,r[side+'_positions'].split()))
    median = float(np.median(z))
    minimum = float(min(z[picks]))
    ratio = minimum/median if median else 0.
    return dict(minimum=minimum,median=median,ratio=ratio)


def cases(root,pair_path,transfer):
    pairs = read(pair_path,'29c724b0e121a5c6119805c6c8555729571209903a22602f4f37ecc9fd67ba66')
    old = read(transfer,'b63ee674571997588fbf9d2d5f68fcc74bbe60e3ddc31ae477d6974f2d2b4e24')
    base = {(r['panel'],r['file'],r['start']):r for r in old if r['stage']=='search'}
    for panel,group in parts(pairs,'panel'):
        ext,cut = ('wav',.6386461593711293) if panel=='Remote' else ('flac',.7195215232941661)
        for stem,batch in parts(group,'file'):
            name, = [k for k in manifest if k.lower()==f'{panel}/{stem}.{ext}'.lower()]
            x,fs = sf.read(checked(root/name,manifest[name]),always_2d=True)
            assert fs==(96000 if panel=='Remote' else 60000)
            for r in batch:
                b = base[panel,stem,r['start']]
                assert b['positions']==r['original_positions'] and b['masks']==r['original_mask']
                assert b['calls']==r['original_issued'] and b['day']==r['day']
                assert float(b['correct']) in (0.,1.)
                for side in ('original','control'):
                    confidence = float(r[side+'_score'])
                    issued = int(r[side+'_issued'])
                    assert (confidence>=cut)==bool(issued)
                    metrics = measure(x[:,0],fs,r,side)
                    if not issued:
                        status = 'held'
                    elif side=='control':
                        status = 'unmarked'
                    elif float(b['correct']):
                        status = 'exact'
                    else:
                        status = 'other' if int(b['complete']) else 'incomplete'
                    yield dict(panel=panel,file=stem,day=r['day'],start=r['start'],side=side,
                               issued=issued,status=status,confidence=confidence,**metrics)


def allocate(group):
    for r in group:
        r.update(raw=r['issued'],uniform=Fraction(r['issued'],2))
    for field in ('day','file'):
        for _,batch in parts(group,field):
            for method in ('ratio','confidence'):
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
            for method in ('raw','uniform','day_ratio','day_confidence','file_ratio','file_confidence'):
                counts = {k:sum(r[method] for r in batch if r['status']==k)
                          for k in ('unmarked','exact','incomplete','other')}
                out = dict(panel=panel,subset=key,method=method,pairs=len(batch)//2,
                           original_holds=sum(not r['issued'] and r['side']=='original' for r in batch),
                           control_holds=sum(not r['issued'] and r['side']=='control' for r in batch),
                           retained=sum(counts.values()),**counts,
                           inexact=counts['incomplete']+counts['other'])
                if key=='all':
                    print(*out.values())
                yield out


data = list(cases(*map(Path,sys.argv[1:])))
assert len(data)==1068
for _,group in parts(data,'panel'):
    allocate(group)
print('zero medians',sum(r['median']==0 for r in data))
print('panel subset method pairs original_holds control_holds retained unmarked exact incomplete other inexact')
write('decisions',data)
write('summary',list(summary(data)))
