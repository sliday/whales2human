"""T-2250. Use the #2247 classifier unchanged on matched intervals without marks."""
from collections import Counter, defaultdict
import csv
from itertools import product
from pathlib import Path
import sys
import numpy as np
from scipy.signal import butter, find_peaks, sosfiltfilt
from scipy.special import expit
import soundfile as sf

sys.path.insert(0,str(Path(__file__).parent.resolve()))
from id_emptysearch_support import checked, here, read, source, write

# #2247 at 6374e5529, first bit fixed to eliminate duplicate masks.
masks = np.array([(1,)+z for z in product([0,1],repeat=6) if not all(z)])
basis = masks-masks.mean(axis=1,keepdims=True)
basis /= np.linalg.norm(basis,axis=1,keepdims=True)
coefficients = {
    'S04': (.6386461593711293, [0.5968389298186113, -0.23408584725302822, 1.622149559745255,
                                1.8069611689308562, 0.8798698807153084]),
    'Remote': (.7195215232941661, [0.7629854234119887, 0.4753491025428497, 0.9591761297153312,
                                   1.0237195151248737, 1.6080949910263154])
}


def models(root):
    path = checked(root/'2173-id-partitionrisk-decisions.csv','b0d8bbde39c0e98d58d412550f45586ab0ccf979ae8b1d7b567ab6b4db7aaf53')
    with path.open() as f:
        rows = list(csv.DictReader(f))
    out = {}
    for panel,(cut,b) in coefficients.items():
        z = np.array([[float(r[k]) for k in ('spectrum','distance','gap','agree')]
                      for r in rows if r['panel']==panel])
        out[panel] = (cut,b,z.mean(axis=0),z.std(axis=0))
    return out


def describe(x):
    z = x-x.mean(axis=1,keepdims=True)
    spec = abs(np.fft.rfft(z*np.hanning(z.shape[1]),axis=1))[:,30:201]
    norms = np.linalg.norm(spec,axis=1,keepdims=True)
    if np.any(norms==0):
        return None
    spec /= norms
    total = np.sum((spec-spec.mean(axis=0))**2)
    if total==0:
        return None
    gain = np.sum((basis@spec)**2,axis=1)
    levels = (basis@np.log(z.std(axis=1)))**2
    winners = np.flatnonzero(gain>=gain.max()-1e-10)
    loud = np.flatnonzero(levels>=levels.max()-1e-10)
    agree = int(len(winners)==len(loud)==1 and winners[0]==loud[0])
    g = masks[winners[0]].astype(bool)
    distance = np.linalg.norm(spec[g].mean(0)-spec[~g].mean(0)) if len(winners)==1 else 0
    values = np.array([gain.max()/total,distance,np.diff(np.sort(gain)[-2:])[0],agree])
    return values,'|'.join(''.join(map(str,masks[w])) for w in winners)


def proposal(x,lo,hi,fs,model):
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
    times = np.array(sorted(picks),int)+lo
    cuts = x[times[:,None]+np.arange(-2*ms,8*ms)]
    out = dict(positions=' '.join(map(str,times)),clip=int(np.any(abs(cuts)>=.999)),
               reason='short',mask='',score='',issued=0,singleton=0)
    if len(picks)!=7:
        return out
    features = None if np.any(np.ptp(cuts,axis=1)==0) else describe(cuts)
    if features is None:
        out['reason'] = 'degenerate'
        return out
    z,mask = features
    threshold,b,mu,sd = model
    score = float(expit(b[0]+((z-mu)/sd)@b[1:]))
    issued = int(score>=threshold)
    out.update(reason='scored',score=score,mask=mask,issued=issued,
               singleton=int(issued and '|' not in mask and mask.count('1') in (1,6)))
    return out


def compare(root,table):
    model = models(root)
    originals = {(r['panel'],r['file'],r['start']):r for r in read(table) if r['stage']=='search'}
    groups = defaultdict(list)
    support = checked(here/'id-emptysearch-support.csv','635700ea0ccc21b0954238d4cfced48450b774dbf7d84d6a8f11dada6ab2fd4b')
    with support.open() as f:
        for r in csv.DictReader(f):
            groups[r['panel'],r['file']].append(r)
    for (panel,stem),rows in groups.items():
        remote = panel=='Remote'
        data,fs = sf.read(source(root,panel,stem,'wav' if remote else 'flac'),always_2d=True)
        for r in rows:
            ref = originals[panel,stem,r['start']]
            row = dict(r,tracks=ref['tracks'])
            for side,prefix in [('original',''),('control','control_')]:
                if side=='control' and r['reason']!='paired':
                    continue
                a = proposal(data[:,0],int(r[prefix+'lo']),int(r[prefix+'hi']),fs,
                             model['S04' if remote else 'Remote'])
                if side=='original':
                    assert a['positions']==ref['positions'] and a['mask']==ref['masks']
                    assert a['issued']==int(ref['calls']) and abs(a['score']-float(ref['p']))<1e-10
                row.update({side+'_'+key:v for key,v in a.items()})
            if r['reason']=='paired':
                yield row


def totals(rows):
    n = len(rows)
    files = Counter(r['file'] for r in rows)
    out = dict(n=n,files=len(files),days=len(set(r['day'] for r in rows)))
    for side in ('original','control'):
        calls = sum(r[side+'_issued'] for r in rows)
        rate = sum(r[side+'_issued']/files[r['file']] for r in rows)/len(files)
        out.update({side+'_calls':calls,side+'_equal_file':round(rate,8),
                    side+'_clipped':sum(r[side+'_clip'] for r in rows),
                    side+'_unscored':sum(r[side+'_reason']!='scored' for r in rows),
                    side+'_singletons':sum(r[side+'_singleton'] for r in rows)})
    both = sum(r['original_issued']*r['control_issued'] for r in rows)
    a,b = out['original_calls'],out['control_calls']
    out.update(both=both,original_only=a-both,control_only=b-both,neither=n-a-b+both,
               passes=int(b<a and 10*b<=n))
    return out


def summary(data):
    for panel in ('Remote','S04'):
        group = [r for r in data if r['panel']==panel]
        subsets = {'all':group}
        for field in ('tracks','day','file'):
            for value in sorted(set(r[field] for r in group)):
                subsets[field+'_'+value] = [r for r in group if r[field]==value]
                if field=='day':
                    subsets['drop_'+value] = [r for r in group if r[field]!=value]
        for name,rows in subsets.items():
            t = totals(rows)
            if name=='all' or name.startswith('tracks_'):
                print(panel,name,*t.values())
            yield dict(panel=panel,subset=name,**t)


data = list(compare(*map(Path,sys.argv[1:])))
assert len(data)==534
print('panel subset',*totals(data))
write('decisions',data)
write('summary',list(summary(data)))
