"""Preserve original intervals while independently placing rows in merged clips."""
from collections import Counter,defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import sys
import numpy as np

here = Path(__file__).parent
anchor,folder = map(Path,sys.argv[1:])
views = ('clean','matched','blocked')


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def write(name,rows):
    with (here/f'id-nameclock-{name}.csv').open('w') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


peaks = read(folder/'id-nameoverlap-peaks.csv','479b80fc8bba3e6f75ccd25ecaa9e967e491e21bcd3c2a7fb234cd68dd182afa')
prior = {(r['component'],r['source']):r for r in read(folder/'id-nameoverlap-decisions.csv',
         'f8adf1ba276d363210b6fda00753d6b45a618d1c565d9d5cceab5e716210aebc') if r['mode']=='row'}
anchors = read(anchor,'5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
freq = Counter(r['window'] for r in anchors)
raw = defaultdict(list)
for r in anchors:
    raw[r['component']].append((int(r['offset'])+int(r['local']),r['clip'],r['window']))


def draws(c,v,span,original,times,blockers):
    bounds = []
    for orig,t in zip(original,times):
        all_times = orig+t
        bounds.append((-min(all_times),span-max(all_times)))
    assert all(lo<=0<hi for lo,hi in bounds)
    rng = np.random.default_rng(2312+10*int(c)+v)
    tried = 0
    accepted = []
    while tried<1000000:
        shifts = np.column_stack([rng.integers(lo,hi,10000) for lo,hi in bounds])
        candidates = np.column_stack([shifts[:,0,None]+times[0],shifts[:,1,None]+times[1],
                                      np.broadcast_to(blockers,(10000,len(blockers)))])
        ok = np.min(np.diff(np.sort(candidates,axis=1),axis=1),axis=1)>441
        accepted.append(shifts[ok])
        tried += 10000
        if sum(map(len,accepted))>=10000:
            break
    all_kept = np.concatenate(accepted)
    shifts = all_kept[:10000]
    lag = shifts[:,0]-shifts[:,1]
    obs = dict(space0=bounds[0][1]-bounds[0][0],space1=bounds[1][1]-bounds[1][0],
               tried=tried,accepted=len(all_kept),used=len(shifts),distinct=len(np.unique(lag)),
               unchanged=int(sum(lag==0)),span=int(np.ptp(lag)) if len(lag) else 0)
    return shifts,obs


def support():
    for row in peaks:
        c = row['component']
        old = prior[c,'all']
        if old['past']!='1' or old['balanced']!='1':
            continue
        origin = int(row['origin'])
        marks = [(t-origin,i,w) for t,i,w in raw[c]]
        clips = sorted({i for t,i,w in marks})
        if len(clips)!=2:
            print('Excluded clip count',c,len(clips))
            continue
        original = [[t for t,j,w in marks if j==i] for i in clips]
        clean = [[t for t,j,w in marks if j==i and freq[w]==1 and
                  sum(abs(t-u)<=441 for u,_,_ in marks)==1] for i in clips]
        pos = sorted(map(int,row['picks'].split()))
        retained = [[p for p in pos if any(abs(p-t)<=88 for t in group)] for group in clean]
        other = sorted(set(pos)-set(retained[0])-set(retained[1]))
        assert min(map(len,clean))>=2 and int(min(map(len,retained))>=2)==int(prior[c,'pool']['balanced'])
        for v,name in enumerate(views):
            times = retained if v else clean
            if min(map(len,times))<2:
                continue
            blockers = other if v==2 else []
            span = int(row['samples'])
            shifts,stats = draws(c,v,span,original,times,blockers)
            keep = stats['used']==10000 and stats['distinct']>=2
            info = dict(component=c,day=old['day'],names=old['names'],view=name,samples=span,
                        marks0=len(times[0]),marks1=len(times[1]),blockers=len(blockers),**stats,keep=int(keep))
            yield info,times,blockers,shifts


cases = list(support())
write('support',[r[0] for r in cases])
for v in views:
    sub = [r for r,*_ in cases if r['view']==v and r['keep']]
    print(v,len(sub),len(set(r['day'] for r in sub)),min(r['distinct'] for r in sub),
          min(r['accepted']/r['tried'] for r in sub))


def flags(info,times,blockers,shifts):
    shifts = np.vstack(([0,0],shifts))
    positions = np.column_stack([shifts[:,0,None]+times[0],shifts[:,1,None]+times[1],
                                 np.broadcast_to(blockers,(len(shifts),len(blockers)))])
    assert np.min(np.diff(np.sort(positions,axis=1),axis=1))>441
    assert positions.min()>=0 and positions.max()<info['samples']
    labels = np.repeat([1,2,0],[len(times[0]),len(times[1]),len(blockers)])
    seq = labels[np.argsort(positions,axis=1)]
    w = np.lib.stride_tricks.sliding_window_view(seq,4,axis=1)
    first,second,third,last = np.moveaxis(w,2,0)
    usable = (first+second==3)
    alt = (usable & (first==third) & (second==last)).any(axis=1)
    nested = (usable & (first==last) & (second==third)).any(axis=1)
    return np.column_stack([alt,nested]).astype(int)


def summary():
    matched = {r['component'] for r,*_ in cases if r['view']=='matched' and r['keep']}
    for view in (*views,'clean_subset'):
        sub = [r for r,*_ in cases if r['keep'] and
               (r['view']==view or (view=='clean_subset' and r['view']=='clean' and r['component'] in matched))]
        if len(sub)<4 or len({r['day'] for r in sub})<2:
            continue
        scopes = [('total','',sub)]
        for field in ('day','names'):
            for value in sorted({r[field] for r in sub}):
                scopes.append((field,value,[r for r in sub if r[field]==value]))
                if field=='day':
                    scopes.append(('omit',value,[r for r in sub if r[field]!=value]))
        scopes += [('component',r['component'],[r]) for r in sub]
        for scope,v,part in scopes:
            scores = sum(results[r['view'],r['component']] for r in part)
            diff = scores[:,0]-scores[:,1]
            yield dict(view=view,scope=scope,value=v,n=len(part),alternating=scores[0,0],nested=scores[0,1],
                       diff=diff[0],expected_alt=scores[1:,0].mean(),expected_nested=scores[1:,1].mean(),
                       expected_diff=diff[1:].mean(),at_least=(diff[1:]>=diff[0]).mean())


results = {(r['view'],r['component']):flags(r,t,b,s) for r,t,b,s in cases if r['keep']}
write('summary',list(summary()))
