"""Select one peak for review by recurring shape outside the search."""
import csv
from collections import defaultdict
from hashlib import file_digest
from pathlib import Path
import sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, find_peaks, sosfiltfilt

here = Path(__file__).resolve().parent
root, table = map(Path, sys.argv[1:])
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


def picks(x,ms,margin):
    sos = butter(4,[3000,20000],fs=1000*ms,btype='bandpass',output='sos')
    z = sosfiltfilt(sos,x)
    peaks = find_peaks(abs(z))[0]
    peaks = peaks[(peaks>=margin*ms)&(peaks<len(x)-margin*ms)]
    chosen = []
    for p in peaks[np.argsort(-abs(z[peaks]),kind='stable')]:
        if all(abs(p-q)>10*ms for q in chosen):
            chosen.append(p)
            if len(chosen)==7:
                break
    times = np.array(sorted(chosen),int)
    v = z[times[:,None]+np.arange(-ms,ms)]
    v -= v.mean(1,keepdims=True)
    norms = np.linalg.norm(v,axis=1,keepdims=True)
    return times,abs(z[times]),np.divide(v,norms,out=np.zeros_like(v),where=norms>0)


def windows():
    groups = defaultdict(list)
    with checked(table, 'b63ee674571997588fbf9d2d5f68fcc74bbe60e3ddc31ae477d6974f2d2b4e24').open() as f:
        references = {}
        for r in csv.DictReader(f):
            key = r['panel'],r['file'],r['start']
            if r['stage']=='reference':
                references[key] = np.array(r['positions'].split(),int)
            elif r['stage']=='search':
                groups[key[:2]].append((references[key],r))
    for (panel,name),rows in groups.items():
        ext = 'wav' if panel=='Remote' else 'flac'
        rel, = [k for k in manifest if k.lower()==f'{panel}/{name}.{ext}'.lower()]
        audio,fs = sf.read(checked(root/rel,manifest[rel]),always_2d=True)
        x = audio[:,0]
        ms = fs//1000
        length = 1050*ms
        bank = {}
        for t,r in rows:
            grid = 50*ms
            lo = t[0]//grid*grid-45*ms
            hi = -(-t[-1]//grid)*grid+45*ms
            right = len(x)-1-hi
            edge = 0 if lo>=right else len(x)-2*length
            assert edge+2*length+1000*ms<=lo or hi+1+1000*ms<=edge
            if edge not in bank:
                bank[edge] = [picks(x[j:j+length],ms,25) for j in (edge,edge+length)]
            times,heights,waves = picks(x[lo:hi+1],ms,20)
            times += lo
            assert list(times)==list(map(int,r['positions'].split()))
            scores = [(abs(waves@z.T)).max(axis=1,initial=0) for _,_,z in bank[edge]]
            similarity = np.minimum(*scores)
            review,weak = int(similarity.argmax()),int(heights.argmin())
            extra = abs(times[:,None]-t).min(1)>2*ms
            n = int(extra.sum())
            assert n==7-int(r['marks2'])
            hit,base = int(extra[review]),int(extra[weak])
            yield dict(panel=panel,file=name,day=r['day'],start=r['start'],edge=edge,
                       bank1=len(bank[edge][0][0]),bank2=len(bank[edge][1][0]),
                       positions=r['positions'],extra=''.join(map(str,extra.astype(int))),
                       height=' '.join(map(str,heights)),first=' '.join(map(str,scores[0])),
                       second=' '.join(map(str,scores[1])),selected=times[review],weakest=times[weak],
                       n=1,unmatched=n,mixed=int(0<n<7),incomplete_call=int(n>0 and int(r['calls'])),
                       recurrent=hit,weak=base,wins=hit*(1-base),losses=base*(1-hit),same=int(review==weak))


def summarize(rows):
    for panel in ['Remote','S04']:
        data = [r for r in rows if r['panel']==panel]
        subsets = [('all','',data)]
        for attr in ['file','day']:
            for key in sorted({r[attr] for r in data}):
                subsets.append((attr,key,[r for r in data if r[attr]==key]))
                subsets.append(('drop_'+attr,key,[r for r in data if r[attr]!=key]))
        for scope,key,subset in subsets:
            for kind in ['all','mixed','incomplete_call']:
                sub = [r for r in subset if kind=='all' or r[kind]]
                totals = {k:sum(r[k] for r in sub) for k in list(rows[0])[14:]}
                assert totals['wins']-totals['losses']==totals['recurrent']-totals['weak']
                yield dict(panel=panel,scope=scope,key=key,kind=kind,**totals,uniform=round(totals['unmatched']/7,6))


def save(kind,rows):
    with (here/f'id-detectionreview-{kind}.csv').open('w') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


rows = list(windows())
assert len(rows)==537
save('decisions',rows)
save('summary',list(summarize(rows)))
