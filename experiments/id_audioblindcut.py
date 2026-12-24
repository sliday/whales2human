"""Blind selection inside pre-cut files with frozen five-click trials."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import sys
import numpy as np
from scipy.signal import butter,sosfiltfilt,find_peaks

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here/'s07-join-audit'))
from common import read_pcm


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-audioblindcut-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


slots = read(Path(sys.argv[2]),'2db73a304050460a87541c3831e0a58067de09961b409705ac3b7e946ece22f3')
prior = {r['clip']:r for r in read(Path(sys.argv[3]),'e5af30e8fdb84941e73f77712502a23655f516d2632396ed901377cf9cad79d5')}
meta = {r['clip']:r for r in read(Path(sys.argv[4]),'9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')}
features = {r['clip']:r for r in read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')}
anchors = read(here/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
paths = {str(i):Path(sys.argv[1])/f'S07/{i}.wav' for i in range(1,363)}
assert sha256(b''.join(sha256(p.read_bytes()).digest() for p in paths.values())).hexdigest()=='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3'
sos = butter(4,(3000,20000),btype='bandpass',fs=44100,output='sos')
lags = np.arange(89,221)
bins = np.flatnonzero(np.diff(lags*10000//44100,prepend=-1))


def detect(x):
    y = abs(sosfiltfilt(sos,x))
    candidates = find_peaks(y)[0]
    picks = []
    for t in candidates[np.argsort(-y[candidates],kind='stable')]:
        if all(abs(t-u)>441 for u in picks):
            picks.append(int(t))
            if len(picks)==5:
                break
    return sorted(picks)


def measure(x,times):
    if len(times)!=5:
        return None
    curves = []
    for t in times:
        if t<88 or t+353>len(x):
            return None
        v = x[t-88:t+353]
        u = v-v.mean()
        ac = np.correlate(u,u,'full')[440:]
        if not ac[0]:
            return None
        curves.append(abs(ac[lags])/ac[0])
    curve = np.mean(curves,axis=0)
    profile = np.maximum.reduceat(curve,bins)
    if not np.linalg.norm(profile):
        return None
    return lags[curve.argmax()],profile/np.linalg.norm(profile),profile


def clipped(x,times):
    return sum(np.any((v<=-32768)|(v>=32767)) for t in times
               if len(v:=x[max(t-88,0):t+353]))


values,inventory = {},{}
for i in sorted({i for r in slots for i in [*r['pair'].split(),r['clip']]},key=int):
    pcm,rate = read_pcm(str(paths[i]))
    assert rate==44100 and pcm.shape[1]==1
    x = pcm[:,0].astype(float)
    picks = detect(x)
    values[i,'blind'] = measure(x,picks)
    own = [a for a in anchors if a['clip']==i]
    times = sorted(int(a['local']) for a in own)
    assert len(times)==5 and min(np.diff(times))>=486
    matches = {t:u for t in times for u in picks if abs(t-u)<=88}
    assert len(set(matches.values()))==len(matches)
    values[i,'marked'] = measure(x,times)
    base = values[i,'marked']
    assert base[0]==float(features[i]['x39'])
    np.testing.assert_allclose(base[2],[float(features[i][f'x{k}']) for k in range(9,39)],atol=1e-12,rtol=0)
    if i in prior:
        assert picks==list(map(int,prior[i]['samples'].split()))
    inventory[i] = dict(clip=i,day=meta[i]['day'],old=int(i in prior),matched=len(matches),
                        refused=int(values[i,'blind'] is None),clipped=clipped(x,picks),
                        marked_lag=base[0],blind_lag=values[i,'blind'][0] if values[i,'blind'] else '')
write('clips',list(inventory.values()))


def decision(r,arm,k):
    a,b = r['pair'].split()
    q = r['clip']
    assert meta[q]['label']==r['label']
    gallery = 'blind' if arm in ('both','reference') else 'marked'
    A,B = values[a,gallery],values[b,gallery]
    Q = values[q,'blind' if arm in ('both','query') else 'marked']
    if any(v is None for v in (A,B,Q)):
        return '', '', 'search'
    if k=='peak':
        u,v = -abs(A[0]-Q[0]),-abs(B[0]-Q[0])
        tied = u==v
    else:
        u,v = A[1]@Q[1],B[1]@Q[1]
        tied = abs(u-v)<=1e-12
    best = max(u,v)
    winner = '' if tied else meta[a if u>v else b]['label']
    reason = 'tie' if tied else 'below' if best<float(r[k+'_cut']) else 'issued'
    if arm=='marked':
        assert winner==r[k+'_winner'] and abs(best-float(r[k]))<1e-12
        assert int(reason=='issued')==int(r[k+'_accept'])
    return best,winner,reason


rows,counts = [],[]
for panel in ('duration','unmixed'):
    pool = [r for r in slots if r['panel']==panel]
    available = [r for r in pool if int(r['available'])]
    for k in ('peak','profile'):
        baseline = {}
        for arm in ('marked','query','reference','both'):
            group = []
            for r in available:
                score,winner,reason = decision(r,arm,k)
                if r['role']=='outsider':
                    verdict = 'false_accept' if reason=='issued' else 'outsider_hold'
                elif reason!='issued':
                    verdict = 'member_hold'
                else:
                    verdict = 'hit' if winner==r['label'] else 'wrong'
                idx = (r['pair'],r['clip'])
                original = baseline.setdefault(idx,verdict)
                group.append(dict(panel=panel,metric=k,arm=arm,day=r['day'],pair=r['pair'],clip=r['clip'],
                                  label=r['label'],role=r['role'],score=score,cut=r[k+'_cut'],winner=winner,
                                  reason=reason,outcome=verdict,original=original))
            rows.extend(group)
            for cut,val in [('all','')]+[(c,v) for c in ('day','label','clip') for v in sorted({r[c] for r in pool})]:
                sub = [r for r in group if not val or r[cut]==val]
                missing = [r for r in pool if not int(r['available']) and (not val or r[cut]==val)]
                rec = dict(panel=panel,metric=k,arm=arm,cut=cut,value=val,n=len(sub),
                           unavailable=len(missing),clips=len({r['clip'] for r in sub}),
                           references=len({i for r in sub for i in r['pair'].split()}))
                for field,items in [('outcome',('hit','wrong','member_hold','false_accept','outsider_hold')),
                                    ('reason',('search','tie','below'))]:
                    for target in items:
                        matching = [r for r in sub if r[field]==target]
                        rec[target] = len(matching)
                        rec[target+'_clips'] = len({r['clip'] for r in matching})
                        if field=='outcome':
                            rec[target+'_lost'] = sum(r['original']==target and r[field]!=target for r in sub)
                            rec[target+'_added'] = sum(r['original']!=target for r in matching)
                counts.append(rec)
write('trials',rows)
write('summary',counts)
