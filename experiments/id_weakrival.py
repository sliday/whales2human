"""Timing-only inventory of same-block disjoint early links."""
from collections import Counter,defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import sys
import numpy as np

here = Path(__file__).parent.resolve()
sys.path.insert(0,str(here))
from id_twoarrays import best_match
root = Path(sys.argv[1])
fs = 16000
tracks = defaultdict(dict)
with (here/'id-twoarrays-main-marks.tsv').open() as f:
    for r in csv.DictReader(f,delimiter='\t'):
        if r['track']!='-':
            tracks[r['file']][int(r['track'])]=np.cumsum(list(map(int,r['sample_deltas'].split(','))))
with (here/'id-twoarrays.csv').open() as f:
    manifest = list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-weakrival-{key}.csv').open('w',newline='') as f:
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
    data = list(csv.DictReader(f))


def early(first,second,start,offset):
    base = start*fs
    b = {k:v[(v>=base+offset)&(v<base+offset+15*fs)]-base-offset for k,v in tracks[second].items()}
    targets = {k:v/fs for k,v in b.items() if len(v)}
    selected = {}
    alternatives = defaultdict(list)
    for i,t in tracks[first].items():
        x = t[(t>=base+2*fs)&(t<base+7*fs)]-base
        if len(x)<5:
            continue
        def usable(m):
            mask = abs(x[:,None]+16*m[2]-b[m[3]])<=80
            return int((mask & (mask.sum(0)==1) & (mask.sum(1)[:,None]==1)).sum())>=4
        winner = best_match(x/fs,targets)
        if winner and usable(winner):
            selected[i] = (winner[3],int(winner[2]))
            for k,v in targets.items():
                if k!=winner[3]:
                    alt = best_match(x/fs,{k:v})
                    if alt and usable(alt):
                        alternatives[i].append(int(alt[2]))
    return selected,alternatives


def inventory():
    for info in manifest:
        first,second = info['first'],info['second']
        stamp = first.split('.')[1]
        offset = (int(info['offset'])-51)*fs
        b = tracks[second]
        all_b = np.sort(np.concatenate(list(b.values())))
        with np.load(root/'quality1622'/(Path(second).stem+'.npz')) as z:
            p = np.rint(z['times']*fs).astype(int)
        def count(t):
            return int(np.sum(abs(p-t)<=160))
        for start in range(0,150,15):
            rows = [r for r in data if r['stamp']==stamp and int(r['start'])==start and r['stage']!='other']
            if not rows:
                continue
            links,alts = early(first,second,start,offset)
            for r in rows:
                a,k,d,q,target = map(int,(r['a'],r['b'],r['lag'],r['q'],r['p']))
                assert links[a]==(k,d) and target==q+offset+16*d
                pool = [(abs(lag-d),i,j,lag) for i,(j,lag) in links.items() if a!=i and j!=k]
                separate = [v for v in pool if v[0]>30]
                state,matched = [],[]
                for v in separate:
                    _,i,j,lag = v
                    t = q+offset+16*lag
                    ok = near(b[j],t) if r['stage']=='positive' else not near(all_b,t)
                    if ok:
                        state.append(v)
                        if count(t)==count(target):
                            matched.append(v)
                best = min(matched) if matched else ('',)*4
                yield dict(panel=r['panel'],day=r['day'],stamp=stamp,start=start,q=q,a=a,b=k,
                           lag=d,stage=r['stage'],guard=r['guard'],peaks=count(target),
                           same_a=len(alts[a]),same_a_far=sum(abs(d-v)>30 for v in alts[a]),
                           any_link=len(pool),disjoint=len(separate),same_state=len(state),
                           matched=len(matched),distance=best[0],other_a=best[1],other_b=best[2],other_lag=best[3])


def summarize(rows):
    for panel in ('transfer','screen'):
        subset = [r for r in rows if r['panel']==panel]
        for d in ['all']+sorted({r['day'] for r in subset}):
            for guard in (0,1):
                for stage in ('ungrouped','positive','no_peak'):
                    x = [r for r in subset if r['stage']==stage and int(r['guard'])>=guard and d in ('all',r['day'])]
                    if not x:
                        continue
                    kept = [r for r in x if r['matched']]
                    yield dict(panel=panel,day=d,guard=guard,stage=stage,n=len(x),
                               **{k:sum(r[k]>0 for r in x) for k in ('same_a','same_a_far','any_link','disjoint','same_state','matched')},
                               blocks=len({(r['stamp'],r['start']) for r in kept}),
                               files=len({r['stamp'] for r in kept}),days=len({r['day'] for r in kept}))


rows = list(inventory())
write('support',rows)
write('summary',list(summarize(rows)))

primary = [r for r in rows if r['panel']=='transfer' and r['stage']=='ungrouped' and r['matched']]
positive = [r for r in rows if r['panel']=='transfer' and r['stage']=='positive' and r['matched']]
dates = {r['day'] for r in primary}
if len(primary)<15 or len(dates)<3 or not dates<={r['day'] for r in positive}:
    raise SystemExit('insufficient matched support')

from scipy.signal import butter,sosfiltfilt
import soundfile as sf
by_stamp = {r['first'].split('.')[1]:r for r in manifest}
def calibrators(r):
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
        subset = [r for r in rows if r['stamp']==stamp and r['matched']]
        if not subset:
            continue
        paths = []
        for field in ('first','second'):
            p = root/'dual-audio'/info[field]
            if sha256(p.read_bytes()).hexdigest()!=info[field+'_sha256']:
                raise ValueError(p)
            paths.append(p)
        with sf.SoundFile(paths[0]) as a,sf.SoundFile(paths[1]) as b:
            cache = {}
            for r in subset:
                out = dict(r)
                x = excerpt(a,r['q'])
                for prefix in ('','other_'):
                    spec = dict(stamp=stamp,start=r['start'],**{k:r[prefix+k] for k in ('a','b','lag')})
                    key = tuple(spec.values())
                    if key not in cache:
                        i,j = zip(*calibrators(spec))
                        assert len(i)>=4
                        cache[key] = calibrate(a,i),calibrate(b,j)
                    da,db = cache[key]
                    center = r['q']+(int(info['offset'])-51)*fs+spec['lag']*16
                    delay,v,held = evaluate(x,excerpt(b,center),da,db)
                    out.update({prefix+'center':center,prefix+'delay':delay,prefix+'ch2':v,
                                prefix+'held':np.mean(held),prefix+'a_offsets':' '.join(map(str,da)),
                                prefix+'b_offsets':' '.join(map(str,db))})
                assert abs(out['center']-out['other_center'])>480
                out['delta']=out['held']-out['other_held']
                yield out


def evaluate_days(results):
    for stage in ('ungrouped','positive'):
        sub = [r for r in results if r['stage']==stage and r['panel']=='transfer']
        groups = [('total','',sub)]
        for d in sorted(dates):
            groups.extend([('date',d,[r for r in sub if r['day']==d]),('omit',d,[r for r in sub if r['day']!=d])])
        for scope,key,part in groups:
            for guard in (0,1):
                usable = [r for r in part if int(r['guard'])>=guard]
                if not usable:
                    continue
                layers = defaultdict(list)
                for r in usable:
                    layers[(r['day'],r['stamp'],r['start'])].append([r[k] for k in ('held','other_held','delta')])
                for _ in range(3):
                    nxt = defaultdict(list)
                    for group,v in layers.items():
                        nxt[group[:-1]].append(np.mean(v,axis=0))
                    layers=nxt
                chosen,rival,delta = np.mean(layers[()],axis=0)
                yield dict(stage=stage,scope=scope,key=key,guard=guard,n=len(usable),
                           chosen=chosen,rival=rival,delta=delta,pooled=np.mean([r['delta'] for r in usable]),
                           wins=sum(r['delta']>0 for r in usable))


results = list(score())
write('contrasts',results)
write('dates',list(evaluate_days(results)))
