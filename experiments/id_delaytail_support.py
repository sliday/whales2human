"""Count disjoint comparisons from existing metadata before any waveform scoring."""
from hashlib import sha256
from pathlib import Path
from itertools import combinations
import math
import csv
import sys
import runpy
import numpy as np
from scipy import signal
import soundfile as sf

here=Path(__file__).resolve().parent
root=Path(sys.argv[1])


def read(name,digest):
    p=root/name
    if sha256(p.read_bytes()).hexdigest()!=digest:
        raise ValueError(f'Unexpected digest for {name}')
    with p.open() as f:
        return list(csv.DictReader(f))


anchors=read('marks.csv','49dbaee7947871d3cac8b937578d8ec59dd616494d4ae4b8bc791c8508a3fb02')
source=here/'adeon_listener.py'
if sha256(source.read_bytes()).hexdigest()!='e43937eb6a565e5d13cdb54829a8c938fecc6e3d6b7d77e04c67a82a4a18ab27':
    raise ValueError('Unexpected #1060 implementation')
tdoa=runpy.run_path(str(source))['compute_tdoa_batch']
manifest=root/'prefixes.sha256'
if sha256(manifest.read_bytes()).hexdigest()!='41b8789778742a6a3cde2d04a0e2317953d9f4626df4505d71afb7c8b650084a':
    raise ValueError('Unexpected #2187 manifest')
digests=dict(line.split() for line in manifest.read_text().splitlines())
sos=signal.butter(4,(2000,7500),btype='bandpass',fs=16000,output='sos')
marks={}
audio={}
for name in sorted(set(r['file'] for r in anchors)):
    day=name[8:16]
    p=root/(name+'.prefix')
    if sha256(p.read_bytes()).hexdigest()!=digests[name]:
        raise ValueError('Unexpected audio prefix')
    pcm,fs=sf.read(p,frames=240000)
    assert fs==16000 and pcm.shape==(240000,4)
    x=audio[day]=signal.sosfiltfilt(sos,pcm,axis=0)
    env=abs(signal.hilbert(x,axis=0))
    rows=[r for r in anchors if r['file']==name]
    centers=np.array([int(r['sample']) for r in rows])
    ix=(centers[:,None]+[0,160]).reshape(-1,1)+np.arange(-64,64)
    z=tdoa(x[ix],env[ix],16000)
    delays=z['tau_phat']*1000
    valid=((z['clos_phat']*1000<=30)&(abs(delays).max(axis=1)<=550)&
           (z['wav_r'].min(axis=1)>=.45)&(abs(delays-1000*z['tau_wav']).max(axis=1)<=80))
    for j,(r,t) in enumerate(zip(rows,centers)):
        peak,tail=2*j,2*j+1
        level=20*float(r['log_rms3'])/math.log(10)
        assert abs(level-20*np.log10(np.sqrt(np.mean(x[t-64:t+64,2]**2))))<1e-10
        marks[day,int(t)]=dict(group=r['group'],level=level,lags=delays[peak].tolist(),
                                ok=int(valid[peak]),after=bool(valid[tail] and
                                np.max(abs(delays[peak]-delays[tail]))<=62.5))
assert sum(m['ok'] and m['after'] for m in marks.values())==46
print('day eligible_tails any_neighbor same_group both_peaks similar_lags within_3dB selected both_late_edges both_selected one_dB_selected')
panels={k:[] for k in ("primary","both","one")}
output=panels["primary"]
for day in sorted(set(d for d,t in marks)):
    m={t:v for (d,t),v in marks.items() if d==day}
    edges=[(b-a,a,b) for a,b in combinations(sorted(m),2) if 480<=b-a<=16000
           and any(m[k]['after'] and m[k]['ok'] for k in (a,b))]
    counts=[sum(r['ok'] and r['after'] for r in m.values()),len(edges)]
    edges=[e for e in edges if m[e[1]]['group']==m[e[2]]['group']]
    counts.append(len(edges))
    edges=[e for e in edges if m[e[1]]['ok'] and m[e[2]]['ok']]
    counts.append(len(edges))
    lag=lambda a,b:max(abs(x-y) for x,y in zip(m[a]['lags'],m[b]['lags']))
    db=lambda a,b:abs(m[a]['level']-m[b]['level'])
    edges=[e for e in edges if lag(*e[1:])<=62.5]
    counts.append(len(edges))
    edges=[e for e in edges if db(*e[1:])<=3]

    def disjoint(options):
        used=set()
        keep=[]
        for _,a,b in sorted(options):
            if a not in used and b not in used:
                used.update([a,b])
                keep.append((a,b))
        return keep

    primary=disjoint(edges)
    both=[e for e in edges if all(m[t]['after'] for t in e[1:])]
    one=[e for e in edges if db(*e[1:])<=1]
    print(day,*counts,len(edges),len(primary),len(both),len(disjoint(both)),len(disjoint(one)))
    for label,options in (("primary",edges),("both",both),("one",one)):
        for a,b in disjoint(options):
            panels[label].append(dict(day=day,t1=a,t2=b,after1=int(m[a]['after']),after2=int(m[b]['after']),
                           group=m[a]['group'],max_us=lag(a,b),level_db=db(a,b)))
with (here/'id-delaytail-support.csv').open() as f:
    original=list(csv.DictReader(f))
assert len(original)==len(output)
for row,old in zip(output,original):
    for k,v in row.items():
        if isinstance(v,float):
            assert abs(float(old[k])-v)<1e-9
        else:
            assert str(v)==old[k]
