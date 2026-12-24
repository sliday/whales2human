"""Use two fixed prefixes to assign every subsequent supplied mark for 600 ms."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import numpy as np
import soundfile as sf
import xlrd

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
bootstrap = runpy.run_path(str(here/'id_bootstrap.py'))
methods = ['spectrum','level','background','repeat','elapsed','periodic']


def trials(rows,fs,frames):
    marks = sorted((t,j,k) for ts,j in rows.items() for k,t in enumerate(ts))
    used = set()
    earliest = round(.032*fs)
    for start in range(len(marks)-3):
        prefix = marks[start:start+4]
        times,ids,_ = zip(*prefix)
        a,b,c,d = ids
        if a==b or {a,b}!={c,d} or {a,b}&used:
            continue
        if min(np.diff(times))<=fs//100 or times[-1]-times[0]>.6*fs:
            continue
        if times[0]<earliest or times[-1]+round(.608*fs)>frames:
            continue
        used.update((a,b))
        earliest = times[-1]+round(.640*fs)
        stream = [r for r in marks[start+4:] if r[0]<=times[-1]+round(.600*fs)]
        yield prefix,stream


def spectrum(x):
    mag = abs(np.fft.rfft(x*np.hanning(x.shape[1]),axis=1))[:,30:201]
    n = np.linalg.norm(mag,axis=1,keepdims=True)
    return mag/np.where(n>0,n,1)


def closer(d):
    return ''.join('A' if a<b else 'B' if b<a else '-' for a,b in d)


def assign(prefix,times,x,bg):
    groups = [np.flatnonzero(np.array(list(prefix))==k) for k in 'AB']
    z = x-x.mean(1,keepdims=True)
    rms = np.log(np.maximum(1e-12,np.sqrt((z*z).mean(1,keepdims=True))))
    out = {}
    features = (spectrum(z),rms,spectrum(bg-bg.mean(1,keepdims=True)))
    for key,v in zip(methods[:3],features):
        means = np.stack([v[g].mean(0) for g in groups])
        out[key] = closer(np.linalg.norm(v[4:,None,:]-means,axis=2))
    out['repeat'] = ''.join(prefix[k%4] for k in range(len(times)-4))
    ratio = np.array([(times[4:]-times[j])/(times[j]-times[i]) for i,j in groups]).T
    with np.errstate(divide='ignore'):
        out['elapsed'] = closer(abs(np.log(ratio)))
    out['periodic'] = closer(abs(ratio-np.maximum(1,np.rint(ratio))))
    return out


def collect(remote,probe=None):
    name = 'Remote' if remote else 'S04'
    paths = bootstrap['paths'](root,remote)
    clusters = bootstrap['groups'](paths)[0] if remote else {}
    used_audio,used_prefix = set(),set()
    count = Counter()
    seen = defaultdict(list)
    data = []
    for stem,file in sorted(paths.items()):
        group = min(clusters[stem]) if remote else stem[:5]
        audio,fs = sf.read(file['.wav' if remote else '.flac'],always_2d=True)
        assert fs==(96000 if remote else 60000)
        audio = audio[:,0]
        digest = sha256(audio.tobytes()).digest()
        if digest in used_audio:
            count['duplicate_audio'] += 1
            continue
        used_audio.add(digest)
        sheet = xlrd.open_workbook(str(file['.xls'])).sheet_by_index(0)
        rows = {}
        for j in range(0 if remote else 1,sheet.nrows):
            t = tuple(round(v*fs) for v in sheet.row_values(j)[0 if remote else 4:]
                      if isinstance(v,(int,float)))
            if t:
                rows.setdefault(t,j+1)
        if probe:
            peaks = probe.detect(audio,fs,rows)
        for past,future in trials(rows,fs,len(audio)):
            times = np.array([t for t,_,_ in past+future])
            labels = {past[0][1]:'A',past[1][1]:'B'}
            prefix = ''.join(labels[j] for _,j,_ in past)
            cuts = times[:,None]+np.arange(-round(.002*fs),round(.008*fs))
            x,bg = audio[cuts],audio[cuts-round(.03*fs)]
            keys = [sha256(row.tobytes()).digest() for row in x]
            if tuple(keys[:4]) in used_prefix:
                count['duplicate_prefix'] += 1
                continue
            used_prefix.add(tuple(keys[:4]))
            for k,digest in enumerate(keys):
                seen[digest].append((len(data),k>=4))
            predictions = assign(prefix,times,x,bg)
            truth = ''.join(labels.get(j,'X') for _,j,_ in future)
            a,b = truth.count('A'),truth.count('B')
            kind = ('empty' if not truth else 'other' if not a+b else 'one' if not min(a,b)
                    else 'equal' if a==b else 'unequal')
            count[kind] += 1
            data.append(dict(panel=name,file=stem,group=group,trial=len(data)+1,prefix=prefix,
                             truth=truth,kind=kind,reversal=int(min(a,b)>0 and truth.startswith('B')),
                             clipped=int(np.max(abs(x))>=.999),close=int(min(np.diff(times))<=fs//100),
                             repeated=0,**predictions))
            if probe:
                probe.score(data[-1],times,x,peaks,audio,fs)
    for group in seen.values():
        if len(group)>1:
            count['duplicate_target_occurrences'] += sum(t for _,t in group)
            count['across_trials'] += int(len({i for i,_ in group})>1)
            for i,_ in group:
                data[i]['repeated'] = 1
    print(name,len(data),dict(count),'clipped close repeated third',
          *(sum(r[k] for r in data) for k in ('clipped','close','repeated')),
          sum('X' in r['truth'] for r in data))
    return data


def false_tracks(r,k):
    return sum(c not in r['truth'] and c in r[k] for c in 'AB')


def report(label,data):
    sub = [r for r in data if r['truth']]
    if not sub:
        print(label,'no nonempty trials')
        return
    groups = sorted({r['group'] for r in sub})
    means = np.array([[np.mean([r[k]==r['truth'] for r in sub if r['group']==g])
                       for k in methods] for g in groups])
    print(label,'trials groups marks missing_tracks',len(sub),len(groups),
          sum(len(r['truth']) for r in sub),sum(c not in r['truth'] for r in sub for c in 'AB'))
    print('exact',*[sum(r[k]==r['truth'] for r in sub) for k in methods])
    print('group',np.round(means.mean(0),5))
    print('hits',*[sum(a==b for r in sub for a,b in zip(r[k],r['truth'])) for k in methods])
    print('false_tracks',*[sum(false_tracks(r,k) for r in sub) for k in methods])
    if len(groups)>1:
        loo = (means.sum(0)-means)/(len(groups)-1)
        print('min gain omit',np.round((loo[:,0,None]-loo[:,1:]).min(0),5))


if __name__ == '__main__':
    print('methods',*methods)
    records = []
    for remote in (True,False):
        rows = collect(remote)
        records.extend(rows)
        report('all',rows)
        for k in ('one','unequal','equal','other'):
            report(k,[r for r in rows if r['kind']==k])
        report('2+2',[r for r in rows if sorted(r['truth'])==list('AABB')])
        report('reversal',[r for r in rows if r['reversal']])
        third = [r for r in rows if 'X' in r['truth']]
        report('third',third)
        print('third marks',sum(r['truth'].count('X') for r in third))
        for k in methods:
            print(k,'third assignments',dict(Counter(p for r in third for p,t in zip(r[k],r['truth']) if t=='X')))
        first = {}
        for r in rows:
            first.setdefault(r['file'],r)
        report('first',list(first.values()))
        strict = [r for r in rows if not (r['clipped'] or r['close'] or r['repeated'])]
        report('strict',strict)
        report('strict one',[r for r in strict if r['kind']=='one'])
        for group in sorted({r['group'] for r in rows}):
            report(group,[r for r in rows if r['group']==group])

    with (here/'id-partialstream-decisions.csv').open('w') as f:
        out = csv.DictWriter(f,fieldnames=list(records[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(records)
