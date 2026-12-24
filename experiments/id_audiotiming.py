"""Reconstruct #1802 adjusted offers and their S01 timing coverage."""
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
    with (here/f'id-audiotiming-{key}.csv').open('w',newline='') as f:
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
offers = []
pools = {}
for omit in ['none']+names:
    gallery = [k for k in names if k!=omit]
    for q in tests:
        (best,w),(second,_) = sorted((float(q[k]),k) for k in gallery)[:2]
        neg = [float(r[w]) for r in refs if r['label'] in gallery and r['label']!=w]
        rank = (1+sum(x<=best for x in neg))/(1+len(neg))
        if not (best<second and rank<=.10/len(gallery) and float(q['m'+w])>.10):
            continue
        y = q['label']
        status = 'masked' if y==omit else 'control' if omit!='none' else 'known' if y in names else 'outside'+q['channel']
        for mode in ('type','count'):
            pool = {k:[r for r in refs if r['label']==k and r['n']==q['n'] and
                       (mode=='count' or r['kind']==q['kind'])] for k in gallery}
            n = sum(bool(v) for v in pool.values())
            row = dict(mode=mode,omit=omit,status=status,clip=q['clip'],day=q['date'],channel=q['channel'],
                       label=y,block=q['block'],mixed=q['mixed'],kind=q['kind'],clicks=q['n'],winner=w,
                       cost=best,lead=second-best,hit=int(w==y),available=n,winner_support=len(pool[w]),
                       contest=int(bool(pool[w]) and n>=2),complete=int(n==len(gallery)),
                       sizes=' '.join(f'{k}={len(v)}' for k,v in pool.items()))
            pools[len(offers)] = q,pool
            offers.append(row)

assert Counter((r['status'],r['hit']) for r in offers if r['mode']=='type' and r['status']!='control')=={
    ('known',1):72,('known',0):11,('masked',0):66,('outside1',0):5,('outside2',0):5}
write('coverage',offers)
for mode in ('type','count'):
    for status in ('known','masked','outside1','outside2'):
        Q = [r for r in offers if r['mode']==mode and r['status']==status]
        print(mode,status,len(Q),sum(bool(r['winner_support']) for r in Q),
              *(sum(r[k] for r in Q) for k in ('contest','complete','mixed')),
              Counter((r['kind'],r['available']) for r in Q))

from math import dist
from statistics import median


def vote(q,pool,field):
    def distance(r):
        if field=='shape':
            return dist(q[field],r[field])
        return abs(q[field]-r[field])
    ranking = sorted((median(distance(r) for r in group),name) for name,group in pool.items())
    return ranking[0][1] if ranking[1][0]-ranking[0][0]>1e-12 else ''


votes = []
for i,r in enumerate(offers):
    if r['mode']!='count' or not r['complete']:
        continue
    q,pool = pools[i]
    assert r['omit'] not in pool
    for field in ('shape','duration'):
        choice = vote(q,pool,field)
        votes.append(dict(r,field=field,choice=choice,keep=int(choice==r['winner'])))
results,details = [],[]
for panel in ('all','unmixed'):
    groups = defaultdict(list)
    for r in votes:
        if panel=='all' or not r['mixed']:
            groups[r['day'],r['channel'],r['omit'],r['field']].append(r)
    for group in groups.values():
        k = sum(r['keep'] for r in group)
        cutoff = sorted(r['cost'] for r in group)[k-1] if k else -1
        lower = sum(r['cost']<cutoff for r in group)
        ties = sum(r['cost']==cutoff for r in group)
        weight = (k-lower)/ties if ties else 0
        assert 0<=weight<=1
        for r in group:
            acoustic = weight if r['cost']==cutoff else int(r['cost']<cutoff)
            details.append(dict(r,panel=panel,budget=k,pool=len(group),random=k/len(group),acoustic=acoustic))
        for m in ['random','acoustic']:
            assert abs(sum(r[m] for r in details[-len(group):])-k)<1e-9
    for field in ('shape','duration'):
        for status in ('known','masked','outside1','outside2'):
            sub = [r for r in details if r['panel']==panel and r['field']==field and r['status']==status]
            for col in ('all','day','label','kind'):
                cells = defaultdict(list)
                for r in sub:
                    cells[r.get(col,'all')].append(r)
                for key,cell in cells.items():
                    result = dict(panel=panel,field=field,status=status,by=col,key=key,
                                  offers=len(cell),initial_hits=sum(r['hit'] for r in cell))
                    for method in ('keep','random','acoustic'):
                        for h,label in [(1,'hits'),(0,'wrong')]:
                            result[method+'_'+label] = sum(r[method] for r in cell if r['hit']==h)
                    results.append(result)
write('votes',details)
write('summary',results)
support = []
for k in names:
    group = [r for r in refs if r['label']==k and r['n']==5]
    support.append(dict(name=k,five_clicks=len(group),mixed=sum(r['mixed'] for r in group),
                        unmixed=sum(1-r['mixed'] for r in group)))
write('references',support)
