"""Compare supplied-category and timing corroboration of fixed acoustic offers."""
from collections import Counter, defaultdict
import csv
from datetime import datetime
from hashlib import sha256
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-audionoise-{key}.csv').open('w',newline='') as f:
        w = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


seq = read(here/'id-sequence.csv','82c24412b21b703165a3fe1356a1d6406d6875f61bae0a7418b53996556316ce')
loc = {r['clip']:int(r['line']) for r in read(here/'s07-join-audit/clip-rows.csv',
       '32e6191d3bbe28b43680dcec09abe1e69843de86059a2cb1be63a83ea081ba55')}
dc = dict(enumerate(read(root/'S01/DominicaCodas.csv',
       '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'),2))
blocks = {r['clip']:r['clip'] for r in seq if r['channel']=='0'}
for edge in read(root/'id-pcmfolds-edges.csv','2a9a0c14138c52f5b766816dad8da01102d04c45bfc88bea74ec0f5bfbd84aae'):
    a,b = (blocks[edge[k]] for k in ('a','b'))
    blocks = {k:a if v==b else v for k,v in blocks.items()}
labels = defaultdict(set)
for r in seq:
    i = r['clip']
    s = dc[loc[i]]
    assert (r['label'],r['date'])==(s['IDN'],datetime.strptime(s['Date'].replace('-','/'),'%d/%m/%Y').date().isoformat())
    r['block'] = blocks.get(i,r['part'])
    labels[r['date'],r['block']].add(r['label'])
    n = int(s['nClicks'])
    gaps = [float(s[f'ICI{j}']) for j in range(1,n)]
    assert min(gaps)>0 and float(s['Duration'])>0
    r.update(n=n,kind=s['CodaType'],duration=float(s['Duration']),shape=tuple(x/sum(gaps) for x in gaps))
for r in seq:
    r['mixed'] = int(len(labels[r['date'],r['block']])>1)
refs = [r for r in seq if r['date']=='2005-01-23']
tests = [r for r in seq if r['date']>'2005-01-23']
names = sorted({r['label'] for r in refs})
assert len(refs)==78 and len(tests)==179 and len(names)==4
from math import dist
from statistics import median


def proposal(q,gallery):
    (best,w),(second,_) = sorted((float(q[k]),k) for k in gallery)[:2]
    neg = [float(r[w]) for r in refs if r['label'] in gallery and r['label']!=w]
    rank = (1+sum(x<=best for x in neg))/(1+len(neg))
    if best<second and rank<=.10/len(gallery) and float(q['m'+w])>.10:
        return w


import numpy as np


def winner(x,pool):
    scores = sorted((median(dist(x,r['shape']) for r in g),k) for k,g in pool.items() if g)
    if len(scores)>=2 and scores[1][0]-scores[0][0]>1e-12:
        return scores[0][1]
    return ''


def group(q):
    return q['date'],q['channel'],q['n'],q['kind']


cells = defaultdict(list)
for q in tests:
    cells[group(q)].append(q)
offers = []
pools = {}
for q in tests:
    y = q['label']
    for mask in ([0,1] if y in names else [0]):
        g = [k for k in names if not mask or k!=y]
        w = proposal(q,g)
        if not w:
            continue
        category = q['kind']
        status = 'masked' if mask else 'known' if y in names else 'outside'+q['channel']
        for panel in ('all','no_noise'):
            if panel=='no_noise' and 'NOISE' in category:
                continue
            full = {k:[r for r in refs if r['label']==k and r['n']==q['n'] and
                       (panel=='all' or 'NOISE' not in r['kind'])] for k in g}
            same = {k:[r for r in v if r['kind']==category] for k,v in full.items()}
            freq = {k:len(v) for k,v in same.items()}
            compatible = freq[w]>0
            contest = compatible and sum(x>0 for x in freq.values())>=2
            top = all(freq[w]>v for k,v in freq.items() if k!=w)
            complete = all(full.values())
            row = dict(panel=panel,clip=q['clip'],day=q['date'],channel=q['channel'],kind=category,
                       clicks=q['n'],status=status,label=y,acoustic=w,hit=int(y==w),
                       complete=int(complete),compatible=int(compatible),frequent=int(top),
                       contest=int(contest),common=int(contest and complete),truth_supported=int(bool(freq.get(y))),
                       supported_names=sum(x>0 for x in freq.values()),
                       sizes=' '.join(f'{k}={v}' for k,v in freq.items()),
                       original=int(complete and winner(q['shape'],full)==w),
                       restricted=int(contest and winner(q['shape'],same)==w))
            pools[len(offers)] = q,full,same
            offers.append(row)
assert sum(r['original'] for r in offers if r['panel']=='all' and r['hit'])==18
assert sum(r['original'] for r in offers if r['panel']=='all' and r['status']=='masked')==17
write('offers',offers)

# A random bijection supplies one donor column per test slot, with zero
# rows for refused or excluded queries. Demean twice for exact variance.
def null(indices,method):
    by_cell = defaultdict(list)
    for i in indices:
        by_cell[group(pools[i][0])].append(i)
    records = []
    for key,slots in by_cell.items():
        donors = cells[key]
        n = len(donors)
        scores = np.zeros((n,n))
        for i in slots:
            q,full,same = pools[i]
            w = offers[i]['acoustic']
            pool = full if method=='original' else same
            scores[donors.index(q)] = [winner(d['shape'],pool)==w for d in donors]
        assert scores.trace()==sum(offers[i][method] for i in slots)
        residual = scores-scores.mean(axis=0)-scores.mean(axis=1)[:,None]+scores.mean()
        variance = (residual**2).sum()/(n-1) if n>1 else 0
        records.append(dict(day=key[0],channel=key[1],clicks=key[2],kind=key[3],donors=n,
                            ids=len({d['label'] for d in donors}),slots=len(slots),
                            observed=int(scores.trace()),expected=scores.sum()/n,variance=variance,
                            informative=int(variance>1e-12)))
    return records


out,perms = [],[]
for panel in ('all','no_noise'):
    for status in ('known','masked','outside1','outside2'):
        for scope in ('all','5-NOISE','5703','other'):
            ids = [i for i,r in enumerate(offers) if r['panel']==panel and r['status']==status and
                   (scope=='all' or scope=='5-NOISE' and r['kind']==scope or
                    scope=='5703' and r['label']==scope or scope=='other' and r['label']!='5703')]
            for support,method in [('complete','original'),('contest','restricted'),('common','original'),('common','restricted')]:
                for hit in ([1,0] if status=='known' else [0]):
                    base = [i for i in ids if offers[i]['hit']==hit]
                    use = [i for i in base if offers[i][support]]
                    meta = dict(panel=panel,status=status,scope=scope,support=support,method=method,hit=hit)
                    stat = null(use,method)
                    perms.extend(dict(meta,**r) for r in stat)
                    out.append(dict(meta,offers=len(base),eligible=len(use),
                                    truth_present=sum(offers[i]['truth_supported'] for i in use),
                                    compatible=sum(offers[i]['compatible'] for i in use),
                                    frequent=sum(offers[i]['frequent'] for i in use),
                                    shape=sum(offers[i][method] for i in use),
                                    expected=sum(r['expected'] for r in stat),
                                    sd=sum(r['variance'] for r in stat)**.5,
                                    days=len({r['day'] for r in stat}),
                                    mixed_id_days=len({r['day'] for r in stat if r['ids']>1}),
                                    active_days=len({r['day'] for r in stat if r['informative']}),
                                    active_mixed=len({r['day'] for r in stat if r['informative'] and r['ids']>1})))
write('summary',out)
write('permutations',perms)

choices = [r for r in refs if r['kind']=='5-NOISE' and r['n']==5]
assert Counter(r['label'] for r in choices)=={'5703':1,'5561':10}
swaps = []
for chosen in choices:
    for support,method in [('complete','original'),('contest','restricted')]:
        counts = Counter()
        for i,r in enumerate(offers):
            if r['panel']!='all' or not r[support] or r['clicks']!=5:
                continue
            q,full,same = pools[i]
            if not {'5561','5703'}<=full.keys():
                continue
            pool = dict(full if method=='original' else same)
            if method=='original' or r['kind']=='5-NOISE':
                pool['5703'] = [chosen]
                pool['5561'] = [x for x in pool['5561'] if x not in choices]+[x for x in choices if x!=chosen]
            keep = int(winner(q['shape'],pool)==r['acoustic'])
            key = ('right' if r['hit'] else 'wrong') if r['status']=='known' else r['status']
            counts[key+'_total']+=1
            counts[key]+=keep
            if r['hit'] and r['label']=='5703':
                counts['target']+=keep
        swaps.append(dict(clip=chosen['clip'],original=int(chosen['label']=='5703'),method=method,**counts))
write('swaps',swaps)
