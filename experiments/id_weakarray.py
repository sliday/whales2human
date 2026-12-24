"""Fixed #1600 links, all-track exclusion, time-localized waveform search."""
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
from id_twoarrays import best_match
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
    with (here/f'id-weakarray-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def near(ts,p):
    k = np.searchsorted(ts,p-160)
    return k<len(ts) and ts[k]<=p+160


def timing():
    seen = set()
    for r in manifest:
        first,second = r['first'],r['second']
        stamp = first.split('.')[1]
        day = stamp[:8]
        panel = 'transfer' if day in seen else 'screen'
        seen.add(day)
        offset = (int(r['offset'])-51)*fs
        for key in ('first','second'):
            info = sf.info(root/'dual-audio'/r[key])
            assert info.samplerate==fs and info.channels==4
        b = tracks[second]
        all_b = np.sort(np.concatenate(list(b.values())))
        with np.load(root/'quality1622'/(Path(second).stem+'.npz')) as z:
            loose = np.rint(z['times']*fs).astype(int)
            assert np.all(np.diff(loose)>=0)
        for start in range(0,150,15):
            base = start*fs
            window = {k:(v[(v>=base+offset)&(v<base+offset+15*fs)]-base-offset)/fs for k,v in b.items()}
            for i,t in tracks[first].items():
                early = t[(t>=base+2*fs)&(t<base+7*fs)]
                if len(early)<5:
                    continue
                chosen = best_match((early-base)/fs,window)
                if chosen is None:
                    continue
                _,_,lag,k = chosen
                for q in t[(t>=base+8*fs)&(t<base+13*fs)]:
                    p = q+offset+16*lag
                    residual = int((b[k]-p)[np.argmin(abs(b[k]-p))])
                    stage = ('positive' if abs(residual)<=160 else 'other' if near(all_b,p) else
                             'ungrouped' if near(loose,p) else 'no_peak')
                    ok = [s for s in shifts if not near(all_b,p+16*s)]
                    strict = [s for s in ok if not near(loose,p+16*s)]
                    yield dict(panel=panel,day=day,stamp=stamp,start=start,a=i,b=k,lag=lag,q=q,p=p,
                               guard=int(q>=base+176320),residual=residual,stage=stage,
                               shifts=' '.join(map(str,ok)),strict=' '.join(map(str,strict)))


rows = list(timing())
write('support',rows)
for panel in ('transfer','screen'):
    sub = [r for r in rows if r['panel']==panel]
    print(panel,len(sub),Counter(r['stage'] for r in sub))
    for day in sorted({r['day'] for r in sub}):
        dayrows = [r for r in sub if r['day']==day]
        print(day,Counter(r['stage'] for r in dayrows),sum(r['stage'] in ('no_peak','ungrouped') and bool(r['shifts']) for r in dayrows))
    errors = [abs(r['residual']) for r in sub if r['stage']=='positive']
    print('residual frames',np.quantile(errors,[.5,.9]),'guard',Counter(r['stage'] for r in sub if r['guard']))

# Gate on pre-audited support before reading waveform data.
pos_days = {r['day'] for r in rows if r['panel']=='transfer' and r['stage']=='positive'}
missing = [r for r in rows if r['panel']=='transfer' and r['stage'] in ('no_peak','ungrouped') and r['shifts']]
assert len(missing)==96 and len({r['day'] for r in missing}&pos_days)>=3
sos = butter(4,(2000,7200),fs=fs,btype='bandpass',output='sos')


def get(path,center):
    path.seek(center-800)
    y = path.read(1600,dtype='float64',always_2d=True)[:,1]
    assert len(y)==1600
    return sosfiltfilt(sos,y)


def corr(x,y):
    x = x-x.mean()
    w = np.lib.stride_tricks.sliding_window_view(y,160)
    w = w-w.mean(axis=1,keepdims=True)
    s = abs(w@x)/(np.linalg.norm(w,axis=1)*np.linalg.norm(x))
    a,b = np.r_[0,np.cumsum(y)],np.r_[0,np.cumsum(y*y)]
    energy = b[160:]-b[:-160]-(a[160:]-a[:-160])**2/160
    other = abs(np.correlate(y,x,'valid'))/np.sqrt(energy*(x@x))
    assert len(s)==321 and np.allclose(s,other,rtol=0,atol=1e-8)
    return float(s.max())


def score():
    for item in manifest:
        stamp = item['first'].split('.')[1]
        paths = []
        for field in ('first','second'):
            p = root/'dual-audio'/item[field]
            if sha256(p.read_bytes()).hexdigest()!=item[field+'_sha256']:
                raise ValueError(p)
            paths.append(p)
        with sf.SoundFile(paths[0]) as a,sf.SoundFile(paths[1]) as b:
            for r in rows:
                if r['stamp']!=stamp or r['stage']=='other':
                    continue
                x = get(a,r['q'])[768:928]
                vals = {s:corr(x,get(b,r['p']+16*s)[608:1088]) for s in (0,*shifts)}
                groups = {'positive':shifts} if r['stage']=='positive' else {'missing':list(map(int,r['shifts'].split()))}
                if r['stage']=='no_peak':
                    groups['strict'] = list(map(int,r['strict'].split()))
                for group,idx in groups.items():
                    if idx:
                        control = float(np.mean([vals[s] for s in idx]))
                        yield dict(**r,group=group,actual=vals[0],control=control,delta=vals[0]-control,
                                   contrasts=' '.join(str(vals[s]) for s in idx))


def summarize(data):
    for panel in ('transfer','screen'):
        sample = [r for r in data if r['panel']==panel]
        days = sorted(set(r['day'] for r in sample))
        subsets = [('total','',sample)]
        for d in days:
            subsets.extend([('day',d,[r for r in sample if r['day']==d]),
                            ('omit',d,[r for r in sample if r['day']!=d])])
        for scope,key,part in subsets:
            for guard in (0,1):
                for group in ('positive','missing','strict'):
                    sub = [r for r in part if r['group']==group and r['guard']>=guard]
                    if not sub:
                        continue
                    layers = defaultdict(list)
                    for r in sub:
                        layers[(r['day'],r['stamp'],r['start'])].append([r['actual'],r['control'],r['delta']])
                    sizes = []
                    for _ in range(3):
                        sizes.append(len(layers))
                        temp = defaultdict(list)
                        for k,v in layers.items():
                            temp[k[:-1]].append(np.mean(v,axis=0))
                        layers = temp
                    actual,control,delta = np.mean(layers[()],axis=0)
                    yield dict(panel=panel,scope=scope,key=key,guard=guard,group=group,n=len(sub),
                               blocks=sizes[0],files=sizes[1],days=sizes[2],actual=actual,
                               control=control,delta=delta,pooled=np.mean([r['delta'] for r in sub]))


data = list(score())
write('contrasts',data)
write('summary',list(summarize(data)))
