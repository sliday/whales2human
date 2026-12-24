"""Matched stereo retrieval from pulses or earlier windows."""
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
from statistics import mean
import csv
import sys
import numpy as np
from scipy.signal import resample_poly

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here/'s07-join-audit'))
from common import read_pcm,clip_detections

root,channel,table = map(Path,sys.argv[1:])


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-audiobackground-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


members = read(channel/'id-audiopauses-members.csv','e5c1a42662e96ff8bad2c1e6f5718a8db616ec4bab9665c391b0fe4849edb79f')
line = {int(r['clip']):int(r['s19a_line'])-2 for r in members}
epi = {int(r['clip']):r['group'] for r in members if r['mode']=='episode'}
crop = {int(r['clip']):r['group'] for r in members if r['mode']=='possible'}
src = read(root/'S19A/retagged.csv','17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')[:218]
centers = {int(r['clip']):sorted(set(map(int,r['positions'].split()))) for r in read(
    channel/'id-audiochannel-inventory.csv','f6db221f3b334321a44255f4ce21cddf93c45e72bc9466733e59657ed2f91e69')
    if r['reason']=='used' and r['day']=='2015-03-02'}
pairs = read(table,'d68bc8699a056dcf88de771cc85e1c526b09ea207c44e4799fc77c6cb5b993ca')
assert len(pairs)==459
manifest = dict(reversed(s.split()) for s in (here/'stereo-caller-label.sha256').read_text().splitlines())
lags = np.arange(89,221)
bins = np.flatnonzero(np.diff(lags*10000//44100,prepend=-1))
annotations = []
for j,r in enumerate(src):
    assert r['Tag']=='sw061b'
    stamp = D(r['TsTo'])
    for k in range(int(r['nClicks'])):
        if k:
            stamp += D(r[f'ICI{k}'])
        annotations.append((j,stamp))
values,ok,audit = {},set(),[]
for i in sorted({int(p[c]) for p in pairs for c in ('a','b')}):
    path = root/f'S07/{i}.wav'
    assert sha256(path.read_bytes()).hexdigest()==manifest[f'S07/{i}.wav']
    pcm,rate = read_pcm(str(path))
    assert rate==120000 and pcm.shape[1]==2
    waves = resample_poly(pcm.astype(float),147,400,axis=0).T
    _,_,ts,_,live = clip_detections(str(path))
    assert all(live) and min(np.diff(centers[i]))>=486
    origin = D(src[line[i]]['TsTo'])-D('.5')
    marks = [(j,round((t-origin)*44100)) for j,t in annotations]
    flags = []
    for t in centers[i]:
        u = t-1323
        flags.append(dict(boundary=int(u<88 or u+353>len(waves[0])),
                          center=int(any(abs(u-s)<486 for s in centers[i])),
                          peak_a=int(any(abs(u-s*44100)<486 for s in ts[0])),
                          peak_b=int(any(abs(u-s*44100)<486 for s in ts[1])),
                          own=int(any(abs(u-s)<486 for j,s in marks if j==line[i])),
                          other=int(any(abs(u-s)<707 for j,s in marks if j!=line[i]))))
    failed = sum(any(f.values()) for f in flags)
    audit.append(dict(clip=i,episode=epi[i],windows=len(flags),failed=failed,
                      **{k:sum(f[k] for f in flags) for k in flags[0]}))
    if not failed:
        ok.add(i)
    for mode,shift in [('pulse',0),('early',1323)]:
        if shift and failed:
            continue
        for ch,x in enumerate(waves):
            for parity in (0,1):
                curves,levels = [],[]
                for t in centers[i][parity::2]:
                    v = x[t-shift-88:t-shift+353]
                    assert len(v)==441
                    u = v-v.mean()
                    ac = np.correlate(u,u,'full')[440:]
                    assert ac[0]>0
                    curves.append(abs(ac[lags])/ac[0])
                    levels.append(10*np.log10(ac[0]/441))
                y = np.maximum.reduceat(np.mean(curves,axis=0),bins)
                assert np.linalg.norm(y)>0
                values[mode,i,ch,parity] = y/np.linalg.norm(y),mean(levels)
write('windows',audit)


def compare(mode,i,j,ch,p):
    x,h = values[mode,i,ch,p]
    y,m = values[mode,i,1-ch,1-p]
    z,n = values[mode,j,1-ch,1-p]
    return (x@y-x@z, abs(h-n)-abs(h-m), abs(m-n))


def win(v):
    return 1 if v>0 else 0 if v<0 else .5


def averaged(scores,mode):
    return {mode+'_'+metric:mean(win(s[mode][idx]) for s in scores)
            for idx,metric in enumerate(('profile','level'))}


rows = []
for r in pairs:
    a,b = int(r['a']),int(r['b'])
    assert crop[a]!=crop[b] and epi[a]==epi[b]==r['episode']
    directions = [(i,j,ch,p) for i,j in ((a,b),(b,a)) for ch in (0,1) for p in (0,1)]
    scores = [dict(pulse=compare('pulse',*d)) for d in directions]
    old = averaged(scores,'pulse')
    assert all(old['pulse_'+k]==float(r['split_'+k]) for k in ('profile','level'))
    info = dict(a=a,b=b,episode=epi[a],greedy=int(r['greedy']))
    rows.append(dict(**info,panel='before',n=8,**old,early_profile='',early_level=''))
    if a not in ok or b not in ok:
        continue
    for s,d in zip(scores,directions):
        s['early'] = compare('early',*d)
    for panel in ('matched','level'):
        keep = [s for s in scores if panel=='matched' or max(s['early'][2],s['pulse'][2])<=3]
        if keep:
            rows.append(dict(**info,panel=panel,n=len(keep),
                             **averaged(keep,'pulse'),**averaged(keep,'early')))
write('pairs',rows)
stats = []
for greedy in (0,1):
    for panel in ('before','matched','level'):
        pool = [r for r in rows if r['panel']==panel and r['greedy']>=greedy]
        episodes = sorted({r['episode'] for r in pool})
        for cut,d in [('all','')]+[(c,e) for c in ('episode','omit') for e in episodes]:
            groups = [e for e in episodes if not d or (e==d)==(cut=='episode')]
            sample = [r for r in pool if r['episode'] in groups]
            ids = {s[c] for s in sample for c in ('a','b')}
            row = dict(greedy=greedy,panel=panel,cut=cut,episode=d,groups=len(groups),pairs=len(sample),
                       clips=len(ids),components=len({crop[i] for i in ids}),directions=sum(r['n'] for r in sample))
            for k in ('pulse_profile','pulse_level','early_profile','early_level'):
                row[k] = (mean(mean(s[k] for s in sample if s['episode']==e) for e in groups)
                          if sample and sample[0][k]!='' else '')
            row['delta'] = row['pulse_profile']-row['early_profile'] if row['early_profile']!='' else ''
            stats.append(row)
write('summary',stats)
