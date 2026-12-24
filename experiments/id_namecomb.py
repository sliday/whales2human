"""Sensitivity of supplied-name ordering to anchor and earlier date choices."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import csv
import sys
import wave
import numpy as np

here = Path(__file__).parent
root,table,baseline = map(Path,sys.argv[1:])


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-namecomb-{key}.csv').open('w') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


meta = {int(r['clip']):r for r in read(here/'id-pooledlag-features.csv',
    '3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')}
refs = read(table,'5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
queries = read(baseline,'963dc7fd02467c636059507b8857ab71ee39ebb05ba58a36a381142fe4063f96')
freq = Counter(r['window'] for r in refs)
affected = {int(r['clip']) for r in refs if freq[r['window']]>1}
component,offset = {},{}
groups,by_clip = defaultdict(list),defaultdict(list)
for r in refs:
    i,c,a,d = map(int,(r['clip'],r['component'],r['local'],r['offset']))
    assert component.setdefault(i,c)==c and offset.setdefault(i,d)==d
    groups[c].append((a+d,i,r['window']))
    by_clip[i].append(a)

curves = {}
digest = sha256()
for i in range(1,363):
    path = root/'S07'/f'{i}.wav'
    digest.update(sha256(path.read_bytes()).digest())
    if i in meta:
        with wave.open(str(path)) as f:
            audio = np.frombuffer(f.readframes(f.getnframes()),'<i2').astype(float)
        for t in by_clip[i]:
            x = audio[t-88:t+353].copy()
            x -= x.mean()
            assert len(x)==441 and x@x>0
            curves[i,t] = np.array([abs(x[:-j]@x[j:])/(x@x) for j in range(89,221)])
if digest.hexdigest()!='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3':
    raise ValueError('S07 release mismatch')


def peak(i,ts):
    return int(np.mean([curves[i,t] for t in ts],axis=0).argmax())+89


lags = {i:peak(i,ts) for i,ts in by_clip.items() if i not in affected}


def possibilities(r,i):
    group = groups[int(r['component'])]
    start = min(offset[k] for _,k,_ in group)
    ts = sorted(t-offset[i] for t,k,w in group if i==k and freq[w]==1
                and (t-start)//44100==int(r['second'])
                and sum(abs(t-u)<=441 for u,_,_ in group)==1)
    return [peak(i,pair) for pair in combinations(ts,2)]


def median(label,day,omit):
    bins = defaultdict(list)
    for i,lag in lags.items():
        m = meta[i]
        if m['day']<day and m['day']!=omit and m['label']==label:
            bins[component[i]].append(lag)
    return np.median([np.median(v) for v in bins.values()]) if bins else None


def replay():
    days = sorted({meta[i]['day'] for i in lags})
    for r in queries:
        clips = [int(r[f'clip{i}']) for i in range(2)]
        choices = [possibilities(r,i) for i in clips]
        assert all(q[0]==int(r[f'query{i}']) for i,q in enumerate(choices))
        a,b = np.array(choices[0])[:,None],np.array(choices[1])[None,:]
        for omit in ['none']+[d for d in days if d<r['day']]:
            x,y = [median(meta[i]['label'],r['day'],omit) for i in clips]
            row = {k:r[k] for k in ['component','second','day','names','clip0','clip1']}
            row.update(omit=omit,median0=x,median1=y,n=a.size*b.size)
            if x is None or y is None:
                row.update(first='',correct='',tie='',wrong='',mean='',low='',high='')
            else:
                cost = abs(a-x)+abs(b-y)
                alt = abs(a-y)+abs(b-x)
                credit = (1+np.sign(alt-cost))/2
                row.update(first=credit[0,0],correct=int((credit==1).sum()),
                           tie=int((credit==.5).sum()),wrong=int((credit==0).sum()),
                           mean=credit.mean(),low=credit.min(),high=credit.max())
                if omit=='none':
                    assert row['first']==float(r['lag'])
                    assert x==float(r['median0']) and y==float(r['median1'])
            yield row


def summarize(rows):
    base = {(r['component'],r['second']):r for r in rows if r['omit']=='none'}
    for omit in sorted({r['omit'] for r in rows}):
        section = [r for r in rows if r['omit']==omit]
        for cohort in ['all','5560 5561','others']:
            sub = [r for r in section if cohort=='all' or (r['names']=='5560 5561')==(cohort=='5560 5561')]
            kept = [r for r in sub if r['first']!='']
            if not sub:
                continue
            sizes = Counter(r['component'] for r in kept)
            common = [base[r['component'],r['second']] for r in kept]
            stats = dict(omit=omit,cohort=cohort,exposed=len(sub),kept=len(kept),
                         lost=len(sub)-len(kept),components=len(sizes),
                         combinations=sum(r['n'] for r in kept),
                         any_wrong=sum(r['wrong']>0 for r in kept),
                         all_correct=sum(r['correct']==r['n'] for r in kept),
                         no_correct=sum(r['correct']==0 for r in kept),
                         any_tie=sum(r['tie']>0 for r in kept))
            for prefix,part in [('base',common),('test',kept)]:
                for k in ['first','mean','low','high','correct','tie','wrong']:
                    vals = [r[k]/r['n'] if k in ['correct','tie','wrong'] else r[k] for r in part]
                    stats[f'{prefix}_{k}'] = np.mean(vals) if vals else ''
                    stats[f'{prefix}_{k}_component'] = sum(v/sizes[r['component']] for v,r in zip(vals,part))/len(sizes) if vals else ''
            yield stats


rows = list(replay())
write('decisions',rows)
write('summary',list(summarize(rows)))
