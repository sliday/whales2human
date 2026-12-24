"""Freeze early channel corrections for event alignment."""
from collections import Counter,defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import sys
import numpy as np
from scipy.signal import butter,sosfiltfilt
import soundfile as sf

here = Path(__file__).parent.resolve()
sys.path.insert(0,str(here))
root = Path(sys.argv[1])
fs = 16000
shifts = (-500,-250,250,500)
tracks = defaultdict(dict)
with (here/'id-twoarrays-main-marks.tsv').open() as f:
    for r in csv.DictReader(f,delimiter='\t'):
        if r['track']!='-':
            tracks[r['file']][int(r['track'])]=np.cumsum(list(map(int,r['sample_deltas'].split(','))))
with (here/'id-twoarrays.csv').open() as f:
    manifest = list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-weakassign-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def near(ts,p):
    k = np.searchsorted(ts,p-160)
    return k<len(ts) and ts[k]<=p+160


source = Path(sys.argv[2]) if len(sys.argv)>2 else here/'id-weakarray-support.csv'
if sha256(source.read_bytes()).hexdigest()!='13344c1b349d36fd740dc6c5bfcf8006c9e11b5b88dd2ade0ad5d4a438338107':
    raise ValueError(source)
with source.open() as f:
    rows = list(csv.DictReader(f))
by_stamp = {r['first'].split('.')[1]:r for r in manifest}


def early(r):
    info = by_stamp[r['stamp']]
    offset = (int(info['offset'])-51)*fs
    start = int(r['start'])*fs
    x = tracks[info['first']][int(r['a'])]
    x = x[(x>=start+2*fs)&(x<start+7*fs)]
    y = tracks[info['second']][int(r['b'])]
    y = y[(y>=start+offset)&(y<start+offset+15*fs)]
    m = abs(x[:,None]+offset+16*int(r['lag'])-y)<=80
    i,j = np.where(m & (m.sum(0)==1) & (m.sum(1)[:,None]==1))
    return list(zip(x[i],y[j]))


def eligible(r):
    if r['stage']=='positive':
        return list(shifts)
    s = r['strict'].split() if r['stage']=='no_peak' else [u for u in r['shifts'].split() if u not in r['strict'].split()]
    return list(map(int,s)) if r['stage']!='other' else []


for r in rows:
    r['count']=len(early(r))
    r['controls']=' '.join(map(str,eligible(r)))
write('support',rows)
ready = [r for r in rows if r['controls'] and r['count']>=4]
for panel in ('transfer','screen'):
    print(panel,Counter(r['stage'] for r in ready if r['panel']==panel))
sub = [r for r in ready if r['stage']=='ungrouped' and r['panel']=='transfer']
print(Counter(r['day'] for r in sub))
if len(sub)<15 or len({r['day'] for r in sub})<3:
    raise SystemExit('insufficient matched controls')

sos = butter(4,(2000,7200),fs=fs,btype='bandpass',output='sos')
channels = (0,2,3)


def excerpt(f,t):
    f.seek(t-800)
    data = f.read(1600,dtype='float64',always_2d=True)
    assert data.shape==(1600,4)
    return sosfiltfilt(sos,data,axis=0)


def corr(x,y):
    # Each row of y is one candidate. A single row fixes the shift.
    x = x-x.mean()
    w = np.atleast_2d(y)
    w = w-w.mean(axis=1,keepdims=True)
    return abs(w@x)/(np.linalg.norm(w,axis=1)*np.linalg.norm(x))


def calibrate(audio,times):
    estimates = []
    for t in times:
        v = excerpt(audio,t)
        estimates.append([corr(v[768:928,1],np.lib.stride_tricks.sliding_window_view(v[760:936,c],160)).argmax()-8
                          for c in channels])
    return np.rint(np.median(estimates,axis=0)).astype(int)


def evaluate(x,y,da,db):
    v = corr(x[768:928,1],np.lib.stride_tricks.sliding_window_view(y[608:1088,1],160))
    delay = int(v.argmax())-160
    actual = [corr(x[768+i:928+i,c],y[768+j+delay:928+j+delay,c])[0]
              for c,i,j in zip(channels,da,db)]
    return delay,float(v.max()),actual


def score():
    for stamp,info in by_stamp.items():
        subset = [r for r in ready if r['stamp']==stamp]
        if not subset:
            continue
        paths = []
        for field in ('first','second'):
            p = root/'dual-audio'/info[field]
            if sha256(p.read_bytes()).hexdigest()!=info[field+'_sha256']:
                raise ValueError(p)
            paths.append(p)
        with np.load(root/'quality1622'/(paths[1].stem+'.npz')) as z:
            peaks = np.rint(z['times']*fs).astype(int)
        with sf.SoundFile(paths[0]) as a,sf.SoundFile(paths[1]) as b:
            cache = {}
            for r in subset:
                key = r['start'],r['a'],r['b']
                if key not in cache:
                    i,j = zip(*early(r))
                    cache[key] = calibrate(a,i),calibrate(b,j)
                da,db = cache[key]
                q,p = int(r['q']),int(r['p'])
                x = excerpt(a,q)
                results = []
                for s in [0,*eligible(r)]:
                    t = p+16*s
                    if r['stage']!='positive':
                        assert near(peaks,t)==(r['stage']=='ungrouped')
                    delay,value,held = evaluate(x,excerpt(b,t),da,db)
                    close = int(min(abs(peaks-(t+delay)))<=16)
                    results.append([value,np.mean(held),*held,close])
                    details.append(dict(stamp=stamp,q=q,shift=s,lag=delay,a_offsets=' '.join(map(str,da)),
                                        b_offsets=' '.join(map(str,db)),ch2=value,ch1=held[0],
                                        ch3=held[1],ch4=held[2],near=close))
                target,control = np.array(results[0]),np.mean(results[1:],axis=0)
                out = dict(r)
                for k,v,w in zip(metrics,target,control):
                    out[k]=v
                    out[k+'_shift']=w
                    out[k+'_delta']=v-w
                yield out


def summary(data):
    keys = [k+suffix for k in metrics for suffix in ('','_shift','_delta')]
    for panel in ('transfer','screen'):
        sample = [r for r in data if r['panel']==panel]
        subsets = [('total','',sample)]
        for d in sorted(set(r['day'] for r in sample)):
            subsets.extend([('date',d,[r for r in sample if r['day']==d]),
                            ('omit',d,[r for r in sample if r['day']!=d])])
        for scope,key,part in subsets:
            for guard in (0,1):
                for stage in ('positive','ungrouped','no_peak'):
                    x = [r for r in part if r['stage']==stage and int(r['guard'])>=guard]
                    if not x:
                        continue
                    layers = defaultdict(list)
                    for r in x:
                        layers[(r['day'],r['stamp'],r['start'])].append([r[k] for k in keys])
                    sizes = []
                    for _ in range(3):
                        temp = defaultdict(list)
                        sizes.append(len(layers))
                        for group,values in layers.items():
                            temp[group[:-1]].append(np.mean(values,axis=0))
                        layers = temp
                    out = dict(zip(keys,np.mean(layers[()],axis=0)))
                    out.update({'pooled_'+k:np.mean([r[k] for r in x]) for k in keys})
                    yield dict(panel=panel,scope=scope,key=key,guard=guard,stage=stage,n=len(x),
                               blocks=sizes[0],files=sizes[1],days=sizes[2],**out)


details = []
metrics = ('ch2','held','ch1','ch3','ch4','near')
data = list(score())
write('trace',details)
write('contrasts',data)
write('summary',list(summary(data)))
