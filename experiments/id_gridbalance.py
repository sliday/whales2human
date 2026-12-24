"""Paired recovery on the two-row seconds of the frozen counting task."""
from collections import Counter, defaultdict
import csv
from hashlib import file_digest
from pathlib import Path
import sys

import numpy as np
import soundfile as sf
import xlrd


here = Path(__file__).resolve().parent
root,table = map(Path,sys.argv[1:])
manifest = {}
for k in ('paired-opening','inputs','may-audio'):
    for line in (here/(k+'.sha256')).read_text().splitlines():
        if line.strip():
            digest,name = line.split(maxsplit=1)
            manifest[name] = digest


def checked(path,digest):
    with path.open('rb') as f:
        if file_digest(f,'sha256').hexdigest()!=digest:
            raise ValueError(path)
    return path


def rows_for_file(panel,name,fs):
    rel = f'{panel}/{name}.xls'
    sheet = xlrd.open_workbook(str(checked(root/rel,manifest[rel]))).sheet_by_index(0)
    by_second = defaultdict(list)
    seen = set()
    for i in range(int(panel=='S04'),sheet.nrows):
        times = tuple(round(v*fs) for v in sheet.row_values(i)[4*int(panel=='S04'):]
                      if isinstance(v,(int,float)))
        if times in seen:
            continue
        seen.add(times)
        for t in times:
            by_second[t//fs].append((t%fs,i+1))
    return by_second


def measure(row,f,marks):
    fs = f.samplerate
    ms = fs//1000
    j = int(row['second'])
    t,labels = map(np.array,zip(*sorted(marks)))
    assert list(t)==list(map(int,row['targets'].split()))
    first,last = int(t[0])-2*ms,int(t[-1])+8*ms
    assert j*fs+first>=0 and j*fs+last<=len(f)
    f.seek(j*fs+first)
    x = f.read(last-first,always_2d=True)[:,0]
    cuts = x[t[:,None]-first+np.arange(-2*ms,8*ms)]
    rms = cuts.std(axis=1)
    levels = sorted((float(np.median(rms[labels==v])),v) for v in set(labels))
    (low,a),(high,b) = levels
    n,m = int((labels==a).sum()),int((labels==b).sum())
    k = int(row['gap'])
    picks = np.array(row['picks'].split(),int)
    assert np.diff(np.sort(picks)).min()>10*ms
    distances = abs(picks[:,None]-t)
    within = distances<=2*ms
    assert within.sum(0).max()<=1
    credit = within & (distances==distances.min(1,keepdims=True))
    weights = credit/np.maximum(credit.sum(1,keepdims=True),1)
    result = dict(panel=row['panel'],file=row['file'],day=row['day'],second=j,
                  low_row=a,high_row=b,low_rms=low,high_rms=high,low_n=n,high_n=m,
                  total=n+m,k=k,tie=int(low==high),close=int(np.diff(t).min()<=10*ms),
                  clip=int(row['clip']),cut_clip=int(np.max(abs(cuts))>=.999))
    for mode,q in [('auto',k),('known',n+m)]:
        quiet = weights[:q,labels==a].sum()
        loud = weights[:q,labels==b].sum()
        result.update({mode+'_low':quiet/n,mode+'_high':loud/m,mode+'_diff':loud/m-quiet/n,
                       mode+'_non_target':q-int(within[:q].any(axis=1).sum()),
                       mode+'_ambiguous':int((within[:q].sum(1)>1).sum()),
                       mode+'_shared':int((credit[:q].sum(1)>1).sum())})
        assert abs(quiet+loud+result[mode+'_non_target']-q)<1e-8
    return result


def collect():
    groups = defaultdict(list)
    with checked(table,'31ad58ae20c3e3bc0dee35c00caa2697a3740bc2677747f2e2e8036bd5682057').open() as f:
        for r in csv.DictReader(f):
            groups[r['panel'],r['file']].append(r)
    for (panel,name),rows in groups.items():
        ext = 'wav' if panel=='Remote' else 'flac'
        rel, = [k for k in manifest if k.lower()==f'{panel}/{name}.{ext}'.lower()]
        with sf.SoundFile(root/rel) as f:
            assert f.samplerate==(96000 if panel=='Remote' else 60000) and f.subtype=='PCM_16'
            annotation = rows_for_file(panel,name,f.samplerate)
            for row in rows:
                marks = annotation[int(row['second'])]
                if len({v for _,v in marks})==2:
                    yield measure(row,f,marks)


def summary(rows):
    for panel in ['Remote','S04']:
        data = [r for r in rows if r['panel']==panel and not r['tie']]
        groups = [('all','',data,None)]
        for attr in ['file','day']:
            groups.append(('equal_'+attr,'',data,attr))
            for key in sorted({r[attr] for r in data}):
                groups.append((attr,key,[r for r in data if r[attr]==key],None))
                groups.append(('drop_'+attr,key,[r for r in data if r[attr]!=key],None))
        for kind,rule in [('close',lambda r:r['close']),('separated',lambda r:not r['close']),
                          ('balanced',lambda r:r['low_n']==r['high_n']),
                          ('balanced_separated',lambda r:r['low_n']==r['high_n'] and not r['close']),
                          ('unclipped',lambda r:not r['clip'] and not r['cut_clip']),
                          ('under',lambda r:r['k']<r['total']),('equal',lambda r:r['k']==r['total']),
                          ('over',lambda r:r['k']>r['total'])]:
            groups.append((kind,'',[r for r in data if rule(r)],None))
        for scope,key,sub,attr in groups:
            if not sub:
                continue
            w = np.ones(len(sub))
            if attr:
                freq = Counter(r[attr] for r in sub)
                w = np.array([1/freq[r[attr]] for r in sub])
            result = dict(panel=panel,scope=scope,key=key,n=len(sub),
                          shortfall=sum(max(0,r['total']-r['k']) for r in sub))
            for mode in ('auto','known'):
                for col in ['low','high','diff','non_target','ambiguous','shared']:
                    name = mode+'_'+col
                    values = [r[name] for r in sub]
                    result[name] = np.average(values,weights=w) if col in ('low','high','diff') else sum(values)
            yield result


def save(kind,rows):
    with (here/f'id-gridbalance-{kind}.csv').open('w') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


rows = list(collect())
assert Counter(r['panel'] for r in rows)=={'Remote':320,'S04':257}
print('Tied row medians',sum(r['tie'] for r in rows))
save('seconds',rows)
save('summary',list(summary(rows)))
