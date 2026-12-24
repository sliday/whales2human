"""Audit tied #1399 detections with all original scoring inputs held fixed."""
from collections import defaultdict, Counter
import csv
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np
from scipy.sparse.csgraph import connected_components

here = Path(__file__).resolve().parent
data,anchors,edges = map(Path,sys.argv[1:])
audit = here/'s07-join-audit'


def check(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)


def read(path,digest):
    check(path,digest)
    with path.open() as f:
        return list(csv.DictReader(f))


def write(name,items):
    with (here/f'id-markambiguity-{name}.csv').open('w') as f:
        out = csv.DictWriter(f, fieldnames=list(items[0]), lineterminator='\n')
        out.writeheader()
        out.writerows(items)


check(audit/'common.py','016eb68df012dbc0cf32c306db93cefe301ee446019d4c6d47e1b59a10e4c7b6')
sys.path.insert(0,str(audit))
from common import load_dc,load_map,read_pcm,clip_detections,pattern,match_counts

table = data/'S01/DominicaCodas.csv'
check(table,'53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45')
paths = {i:data/f'S07/{i}.wav' for i in range(1,363)}
if sha256(b''.join(sha256(p.read_bytes()).digest() for p in paths.values())).hexdigest()!='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3':
    raise ValueError('S07')
rows = read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')
pos = {int(r['clip']):i for i,r in enumerate(rows)}
a = np.zeros((len(rows),len(rows)),int)
for r in read(edges,'2a9a0c14138c52f5b766816dad8da01102d04c45bfc88bea74ec0f5bfbd84aae'):
    a[pos[int(r['a'])],pos[int(r['b'])]]=1
n,cl = connected_components(a,directed=False)
block = {i:min(j for j in pos if cl[pos[i]]==cl[pos[j]]) for i in pos}
marks = defaultdict(list)
for r in read(anchors,'5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69'):
    marks[int(r['clip'])].append(int(r['local']))
catalogue = load_dc(table)
locator = load_map()
lags = np.arange(89,221)
starts = np.flatnonzero(np.diff(lags*10000//44100,prepend=-1))


def features(x,times):
    gaps = np.diff(times)
    curves = []
    for t in times:
        y = x[t-88:t+353]
        assert len(y)==441
        v = y-y.mean()
        c = np.correlate(v,v,'full')[440:]
        curves.append(abs(c[lags])/c[0] if c[0] else np.zeros(len(lags)))
    mean = np.mean(curves,axis=0)
    return np.r_[np.pad(gaps/gaps.sum(),(0,9-len(gaps))),np.maximum.reduceat(mean,starts),lags[mean.argmax()]]


def optima(t,p):
    offsets = np.arange(.495,.505125,.00025)
    scores = [(int(h),s,o) for s in (.99,1.,1.01)
              for h,o in zip(match_counts(t,p*s,offsets,.002),offsets)]
    best = max(scores)
    for h,s,o in sorted(scores,reverse=True):
        if h<best[0]:
            break
        q = s*p+o
        nearest = np.array([t[np.argmin(abs(t-x))] for x in q])
        m = tuple(int(round(u*44100)) if abs(u-v)<=.002 else -1 for u,v in zip(nearest,q))
        assert len(set(m)-{-1})==h
        yield m


out,choices = [],[]
for r in rows:
    i = int(r['clip'])
    x = read_pcm(str(paths[i]))[0][:,0]
    t = np.sort(clip_detections(str(paths[i]))[2][0])
    p = pattern(catalogue[locator[i]]['ici'])
    maps = list(optima(t,p))
    sets = list(dict.fromkeys(tuple(v for v in m if v>=0) for m in maps))
    chosen = sets[0]
    assert list(chosen)==marks[i]
    z = np.stack([features(x,s) for s in sets])
    np.testing.assert_allclose(z[0],[float(r[f'x{j}']) for j in range(40)],atol=1e-12,rtol=0)
    cuts = abs(np.array(sets)-chosen)
    for j,s in enumerate(sets):
        choices.append(dict(clip=i,chosen=int(not j),samples='|'.join(map(str,s)),lag=int(z[j,-1])))
    alternatives = set().union(*sets)-set(chosen)
    out.append(dict(clip=i,component=block[i],day=r['day'],label=r['label'],n=len(p),hits=len(chosen),
                    positions=len(maps),maps=len(set(maps)),sets=len(sets),
                    missing_masks=len({tuple(v<0 for v in m) for m in maps}),
                    changed_positions=int((cuts.max(axis=0)>0).sum()),max_shift=int(cuts.max()),
                    far_new=sum(min(abs(u-v) for v in chosen)>=441 for u in alternatives),
                    lag=int(z[0,-1]),lag_change=int(abs(z[:,-1]-z[0,-1]).max())))
write('clips',out)
write('sets',choices)
print('clips, marks, components',len(out),sum(map(len,marks.values())),n)
for key in ('positions','maps','sets','missing_masks','lag_change'):
    print(key,sorted(Counter(r[key] for r in out).items()))
print('missing, shifts, far, any fully separate alternative cut, changed lags',
      sum(r['hits']<r['n'] for r in out),sum(r['changed_positions'] for r in out),
      sum(r['max_shift']>=441 for r in out),sum(r['far_new']>0 for r in out),sum(r['lag_change']>0 for r in out))
print('clip 161',next(r for r in out if r['clip']==161))
print('day label original unique unique_components changed_lag')
for day,label in sorted({(r['day'],r['label']) for r in out}|{('all',r['label']) for r in out}|{('all','all')}):
    sel = [r for r in out if day in ('all',r['day']) and label in ('all',r['label'])]
    keep = [r for r in sel if r['sets']==1]
    print(day,label,len(sel),len(keep),len({r['component'] for r in keep}),sum(r['lag_change']>0 for r in sel))
folds = []
for single in (0,1):
    for day in sorted({r['day'] for r in out}):
        past = [r for r in out if r['day']<day]
        now = [r for r in out if r['day']==day and (not single or r['sets']==1)]
        for omit in ('none','5560','5703'):
            remove = {r['component'] for r in past if r['label']==omit}
            train = [r for r in past if r['component'] not in remove and (not single or r['sets']==1)]
            names = {r['label'] for r in train}
            dates = {y:len({r['day'] for r in train if r['label']==y}) for y in names}
            usable = len(names)>=2 and max(dates.values())>=2
            active = omit=='none' or (any(r['label']==omit for r in past if not single or r['sets']==1)
                                      and any(r['label']==omit for r in now))
            folds.append(dict(unique=single,day=day,omit=omit,fit=len(train),queries=len(now),names=len(names),
                              days5560=dates.get('5560',0),days5703=dates.get('5703',0),
                              active=int(active),usable=int(usable),supported=len(now)*int(usable and active),
                              absent=sum(r['label'] not in names for r in now)*int(usable and active)))
write('folds',folds)
for k in ('none','5560','5703'):
    for s in (0,1):
        pool = [r for r in folds if r['omit']==k and r['unique']==s and r['supported']]
        print(k,s,'supported folds queries absent',len(pool),sum(r['supported'] for r in pool),sum(r['absent'] for r in pool))
