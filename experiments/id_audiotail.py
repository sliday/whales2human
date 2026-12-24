"""Cross-channel retrieval on equal halves of each pulse window."""

from hashlib import sha256
from pathlib import Path
from statistics import mean
import csv
import sys
import numpy as np
from scipy.signal import resample_poly

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here/'s07-join-audit'))
from common import read_pcm

root,channel,table = map(Path,sys.argv[1:])


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-audiotail-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


members = read(channel/'id-audiopauses-members.csv','e5c1a42662e96ff8bad2c1e6f5718a8db616ec4bab9665c391b0fe4849edb79f')
line = {int(r['clip']):int(r['s19a_line'])-2 for r in members}
epi = {int(r['clip']):r['group'] for r in members if r['mode']=='episode'}
crop = {int(r['clip']):r['group'] for r in members if r['mode']=='possible'}
centers = {int(r['clip']):sorted(set(map(int,r['positions'].split()))) for r in read(
    channel/'id-audiochannel-inventory.csv','f6db221f3b334321a44255f4ce21cddf93c45e72bc9466733e59657ed2f91e69')
    if r['reason']=='used' and r['day']=='2015-03-02'}
pairs = read(table,'d68bc8699a056dcf88de771cc85e1c526b09ea207c44e4799fc77c6cb5b993ca')
assert len(pairs)==459
manifest = dict(reversed(s.split()) for s in (here/'stereo-caller-label.sha256').read_text().splitlines())
windows = dict(original=(-88,353,220),band=(-88,353,176),initial=(-88,132,176),
               late=(132,352,176),union=(-88,352,176))
values = {}
for i in sorted({int(p[c]) for p in pairs for c in ('a','b')}):
    path = root/f'S07/{i}.wav'
    assert sha256(path.read_bytes()).hexdigest()==manifest[f'S07/{i}.wav']
    pcm,rate = read_pcm(str(path))
    assert rate==120000 and pcm.shape[1]==2
    waves = resample_poly(pcm.astype(float),147,400,axis=0).T
    assert min(np.diff(centers[i]))>=486
    for mode,(left,right,maximum) in windows.items():
        lags = np.arange(89,maximum+1)
        bins = np.flatnonzero(np.diff(lags*10000//44100,prepend=-1))
        n = right-left
        assert n-maximum>=44
        for ch,x in enumerate(waves):
            for parity in (0,1):
                curves,levels = [],[]
                for t in centers[i][parity::2]:
                    v = x[t+left:t+right]
                    assert len(v)==n
                    u = v-v.mean()
                    ac = np.correlate(u,u,'full')[n-1:]
                    assert ac[0]>0
                    curves.append(abs(ac[lags])/ac[0])
                    levels.append(10*np.log10(ac[0]/n))
                y = np.maximum.reduceat(np.mean(curves,axis=0),bins)
                assert np.linalg.norm(y)>0
                values[mode,i,ch,parity] = y/np.linalg.norm(y),mean(levels)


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
    scores = [{w:compare(w,*d) for w in windows} for d in directions]
    old = averaged(scores,'original')
    assert all(old['original_'+k]==float(r['split_'+k]) for k in ('profile','level'))
    for panel in ('all','level'):
        keep = [s for s in scores if panel=='all' or max(s[w][2] for w in ('initial','late','union'))<=3]
        if not keep:
            continue
        row = dict(a=a,b=b,episode=epi[a],greedy=int(r['greedy']),panel=panel,n=len(keep))
        for mode in windows:
            row.update(averaged(keep,mode))
        rows.append(row)
write('pairs',rows)
stats = []
for greedy in (0,1):
    for panel in ('all','level'):
        pool = [r for r in rows if r['panel']==panel and r['greedy']>=greedy]
        episodes = sorted({r['episode'] for r in pool})
        for cut,d in [('all','')]+[(c,e) for c in ('episode','omit') for e in episodes]:
            groups = [e for e in episodes if not d or (e==d)==(cut=='episode')]
            sample = [r for r in pool if r['episode'] in groups]
            ids = {s[c] for s in sample for c in ('a','b')}
            row = dict(greedy=greedy,panel=panel,cut=cut,episode=d,groups=len(groups),pairs=len(sample),
                       clips=len(ids),components=len({crop[i] for i in ids}),directions=sum(r['n'] for r in sample))
            for w in windows:
                for metric in ('profile','level'):
                    k = w+'_'+metric
                    row[k] = mean(mean(s[k] for s in sample if s['episode']==e) for e in groups)
            early,late,union = (row[w+'_profile'] for w in ('initial','late','union'))
            credit = (late-.5+union-early)/2
            row.update(late_vs_level=late-row['late_level'],interaction=union-early-late+.5,
                       initial_credit=union-.5-credit,late_credit=credit,
                       late_share=credit/(union-.5) if union>.5 else '')
            stats.append(row)
write('summary',stats)
