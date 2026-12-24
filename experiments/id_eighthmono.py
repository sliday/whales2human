"""Frozen completeness prediction at supplied S07 mono intervals."""
from ast import literal_eval
from collections import defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import sys
import wave

import numpy as np
from scipy.signal import butter, find_peaks, sosfiltfilt
from scipy.special import expit


here = Path(__file__).resolve().parent
root, anchors, decisions, models = map(Path,sys.argv[1:])
manifest = {}
for line in (here/'wearer-physics-archives.sha256').read_text().splitlines():
    digest,name = line.split()
    manifest[name] = digest


def checked(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(f'Unexpected SHA-256 for {path}')
    return path


def read(path,digest):
    with checked(path,digest).open() as f:
        return list(csv.DictReader(f))


def parameters():
    lines = checked(models,'4bee0086935a877c4f5130220288b071f1c02173720e9d370746d053077b8f98').read_text().splitlines()
    result = {}
    for line in lines[:4]:
        panel,rest = line.split(' mean ')
        m,rest = rest.split(' sd ')
        s,b = rest.split(' coefficients ')
        mean,sd,coef = [np.array(literal_eval(a)) for a in (m,s,b)]
        assert len(mean)==len(sd)==len(coef)-1
        result[panel,len(mean)] = mean,sd,coef
    assert len(result)==4
    return result


def pcm(crops,lo,hi):
    audio = np.zeros(hi-lo+1,dtype=np.int16)
    seen = np.zeros(len(audio),dtype=bool)
    for clip,offset in sorted(crops.items()):
        name = f'S07/{clip}.wav'
        with wave.open(str(checked(root/name,manifest[name]))) as f:
            assert (f.getframerate(),f.getsampwidth(),f.getnchannels())==(44100,2,1)
            x = np.frombuffer(f.readframes(f.getnframes()),dtype='<i2')
        a,b = max(lo,offset),min(hi+1,offset+len(x))
        if a>=b:
            continue
        take = slice(a-lo,b-lo)
        source = x[a-offset:b-offset]
        assert np.array_equal(audio[take][seen[take]],source[seen[take]])
        audio[take] = source
        seen[take] = True
    assert seen.all()
    return audio.astype(float)


def measure(crops,r):
    t = np.array(r['reference'].split(),int)
    lo = t[0]//2205*2205-1102-882
    hi = -(-t[-1]//2205)*2205+1102+882
    assert lo+882==int(r['first']) and hi-882==int(r['last'])
    sos = butter(4,[3000,20000],fs=44100,btype='bandpass',output='sos')
    z = abs(sosfiltfilt(sos,pcm(crops,lo,hi)))
    peaks = find_peaks(z)[0]
    peaks = peaks[(peaks>=882)&(peaks<len(z)-882)]
    picks = []
    for p in peaks[np.argsort(-z[peaks],kind='stable')]:
        if all(abs(p-q)>441 for q in picks):
            picks.append(p)
            if len(picks)==8:
                break
    times = np.sort(picks[:7])+lo
    assert list(times)==list(map(int,r['picked'].split()))
    hits = abs(times[:,None]-t)<=88
    assert max(hits.sum(0))<=1 and max(hits.sum(1))<=1
    assert hits.sum()==int(r['matches'])
    median = float(np.median(z))
    h7 = float(z[picks[6]])
    h8 = float(z[picks[7]]) if len(picks)>7 else 0.
    return dict(component=r['component'],day=r['day'],rows=int(r['rows']),
                positions=' '.join(str(v+lo) for v in picks),median=median,h7=h7,h8=h8,
                ratio=h7/median if median else 0.,gap=float(np.log(h7/h8)) if h8 else 0.,
                complete=int(hits.sum()==7))


def score(data,parameters):
    for source,constant in [('Remote',138/391),('S04',81/146)]:
        for r in data:
            pred = dict(prior=constant)
            for d,model in [(1,'base'),(2,'aug')]:
                mean,sd,b = parameters[source,d]
                x = np.array([r['ratio'],r['gap']][:d])
                pred[model] = float(expit(b[0]+((x-mean)/sd)@b[1:]))
            yield dict(source=source,**r,**pred)


def summarize(rows):
    for source in ['Remote','S04']:
        group = [r for r in rows if r['source']==source]
        for kind,n in [('all',0),('single',1),('double',2),('three',3)]:
            data = [r for r in group if not n or r['rows']==n]
            dates = sorted({r['day'] for r in data})
            splits = [('all','',data)]
            for day in sorted({r['day'] for r in group}):
                splits += [('day',day,[r for r in data if r['day']==day]),
                           ('omit',day,[r for r in data if r['day']!=day])]
            for scope,day,subset in splits:
                out = dict(source=source,kind=kind,scope=scope,day=day,n=len(subset),
                           complete=sum(r['complete'] for r in subset))
                for model in ('prior','base','aug'):
                    errs = [(r[model]-r['complete'])**2 for r in subset]
                    out[model] = float(np.mean(errs)) if errs else ''
                yield out
            equal = dict(source=source,kind=kind,scope='equal_day',day='',n=len(data),
                         complete=sum(r['complete'] for r in data))
            for model in ('prior','base','aug'):
                equal[model] = float(np.mean([np.mean([(r[model]-r['complete'])**2
                                                       for r in data if r['day']==d]) for d in dates]))
            yield equal


def save(kind,rows):
    with (here/f'id-eighthmono-{kind}.csv').open('w') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


crops = defaultdict(dict)
for a in read(anchors,'5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69'):
    group = crops[a['component']]
    assert group.setdefault(a['clip'],int(a['offset']))==int(a['offset'])
reference = read(decisions,'4d344437a4266fc49615a2490910276c45b1901cd850eef27abc6b83ee388861')
data = [measure(crops[r['component']],r) for r in reference]
assert len(data)==67 and sum(r['complete'] for r in data)==17
assert sum(r['complete'] for r in data if r['rows']==2)==5
print('zero median, no positive eighth',sum(r['median']==0 for r in data),sum(r['h8']<=0 for r in data))
rows = list(score(data,parameters()))
save('decisions',rows)
save('summary',list(summarize(rows)))
