"""Waveform replay after recomputing 705 anchors against pooled 384 times."""
import csv
import hashlib
import json
from pathlib import Path
import sys
import numpy as np
from scipy import signal
import soundfile as sf

HERE = Path(__file__).resolve().parent
ROOT = Path(sys.argv[1])
SOS = signal.butter(4,(2000,7200),fs=16000,btype='bandpass',output='sos')
METHODS = ('winner','margin','gap','near')


def checked(path,digest):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    return path


def read(folder,rec,k):
    path = checked(folder/rec[k],rec[k+'_sha256'])
    with sf.SoundFile(path) as f:
        if f.channels!=4 or f.samplerate!=16000:
            raise ValueError(path)
        return f.read()[:,1].copy()


def band(x,t):
    v = x[t-800:t+800]
    if len(v)!=1600:
        raise ValueError(t)
    return signal.sosfiltfilt(SOS,v)


def score(x,b,t):
    w = np.lib.stride_tricks.sliding_window_view(band(b,t)[608:1088],160)
    w = w-w.mean(axis=1,keepdims=True)
    s = np.abs(w@x)/(np.linalg.norm(w,axis=1)*np.linalg.norm(x))
    if not np.isfinite(s).all():
        raise ValueError(t)
    return float(s.max())


def key(r,m):
    return r[m],-r['sample'],-r['index']


def replay(panel,table,folder):
    with (HERE/table).open() as f:
        manifest = {r['first']: r for r in csv.DictReader(f)}
    data = []
    for name in sorted({w['first'] for w in windows if w['panel']==panel}):
        rec = manifest[name]
        a = read(ROOT/folder,rec,'second')
        b = read(ROOT/folder,rec,'first')
        rows = []
        for w in windows:
            if w['first']!=name or w['panel']!=panel:
                continue
            if (rec['second'],int(rec['offset'])-51)!=(w['second'],w['offset']):
                raise ValueError(name)
            delays = {k:16*ms for k,_,ms,_ in w['links']}
            base = w['block']*320000
            for i,(t,label) in enumerate(w['queries']):
                at = base+t+w['offset']*16000
                error = {k:min(abs(u-t-d) for u in w['pool']) for k,d in delays.items()}
                wave = {}
                for mask in range(1+int(label in delays)):
                    cand = [k for k in delays if not mask or k!=label]
                    possible = [k for k in cand if error[k]<=160]
                    pick = possible[0] if len(possible)==1 else None
                    row = dict(panel=panel,day=w['day'],file=w['second'],block=w['block'],
                               sample=at,index=i,forward=w['forward'],target=label,
                               kind='mask' if mask else 'known' if label in delays else 'outside',
                               called=int(pick is not None),hit=int(pick==label))
                    if pick is not None:
                        if not wave:
                            x = band(a,at)[768:928]
                            x -= x.mean()
                            wave = {k:score(x,b,base+t+d) for k,d in delays.items()}
                        rivals = [k for k in cand if k!=pick]
                        row.update(seed=pick,near=-error[pick],winner=wave[pick],
                                   margin=wave[pick]-max(wave[k] for k in rivals) if rivals else None,
                                   gap=min(error[k] for k in rivals)-error[pick] if rivals else None)
                    rows.append(row)
        natural = [r for r in rows if r['called'] and r['kind']!='mask']
        n = len(natural)//2
        for m in METHODS:
            cut = sorted(key(r,m) for r in natural)[-n] if n else None
            for r in rows:
                if r['called']:
                    r['keep_'+m] = int(cut is not None and key(r,m)>=cut) if r[m] is not None else None
            if sum(r['keep_'+m] for r in natural)!=n:
                raise ValueError('quota')
        data.extend(rows)
    return data


def report(label,data):
    counts = [sum(r['kind']==v for r in data) for v in ('known','outside')]
    for m in ('called',*METHODS):
        field = 'called' if m=='called' else 'keep_'+m
        kept = [r for r in data if r.get(field)]
        natural = [r for r in kept if r['kind']!='mask']
        hits = sum(r['hit'] for r in natural)
        out = sum(r['kind']=='outside' for r in natural)
        undef = sum(r['called'] and r[field] is None for r in data)
        print(label,m,*counts,len(natural),hits,len(natural)-hits-out,out,len(kept)-len(natural),
              undef,sum(r['hit'] for r in data)-hits)


path = checked(HERE/'id-weakreverse-windows.jsonl','632bef9684a1e4065868fe932bb146c842edad2ed652b3c99d376363a2a6734d')
windows = list(map(json.loads,path.read_text().splitlines()))
output = []
print('sample method known outside retained hits wrong outsider_calls masked unsupported_mask lost_hits')
for panel,table,folder in [('transfer','id-twoarrays.csv','dual-audio'),('interior','id-lagtag-interior.csv','dual-interior')]:
    rows = replay(panel,table,folder)
    output.extend(rows)
    report(panel,rows)
    with (HERE/table).open() as f:
        days = {r['first'][8:16] for r in csv.DictReader(f)}
    for d in sorted(days):
        report(d,[r for r in rows if r['day']==d])
        if panel=='transfer':
            report('-'+d,[r for r in rows if r['day']!=d])
    for f in sorted({r['file'] for r in rows}):
        report(f,[r for r in rows if r['file']==f])
with (HERE/'id-weakreverse-decisions.csv').open('w') as f:
    writer = csv.DictWriter(f, fieldnames=max(output,key=len), lineterminator='\n')
    writer.writeheader()
    writer.writerows(output)
