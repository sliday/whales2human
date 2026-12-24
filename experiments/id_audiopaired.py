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
    with (here/f'id-audiopaired-{key}.csv').open('w',newline='') as f:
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


ledger = read(here/'id-audiotiming-votes.csv',
              'da3f2bcda6b1dbeb75f41e2aba694833520d3cf518dc0f28d02d7b5b0d9cacad')
groups = defaultdict(list)
for r in ledger:
    groups[r['day'],r['channel'],r['omit'],r['field'],r['panel']].append(r)
for group in groups.values():
    k = sum(int(r['keep']) for r in group)
    cutoff = sorted(float(r['cost']) for r in group)[k-1] if k else -1
    below = sum(float(r['cost'])<cutoff for r in group)
    n = sum(float(r['cost'])==cutoff for r in group)
    for r in group:
        v = float(r['cost'])
        assert float(r['acoustic'])==((k-below)/n if v==cutoff else float(v<cutoff))
lookup = {(r['clip'],r['omit'],r['field'],r['panel']):r for r in ledger if r['channel']=='0'}


def score(q,gallery,calibration):
    (best,w),(second,_) = sorted((float(q[k]),k) for k in gallery)[:2]
    neg = [float(r[w]) for r in refs if r['label'] in calibration and r['label']!=w]
    rank = (1+sum(x<=best for x in neg))/(1+len(neg))
    return w,rank,best<second and float(q['m'+w])>.10


def verify(q,pool,field,r):
    def distance(x):
        return dist(q[field],x[field]) if field=='shape' else abs(q[field]-x[field])
    ranking = sorted((median(distance(x) for x in g),w) for w,g in pool.items())
    choice = ranking[0][1] if ranking[1][0]-ranking[0][0]>1e-12 else ''
    assert choice==r['choice'] and int(choice==r['winner'])==int(r['keep'])
    return choice


audit,details = [],[]
for q in tests:
    y = q['label']
    if y not in names:
        continue
    omit = [k for k in names if k!=y]
    w,rank,passed = score(q,names,names)
    state = ('right' if w==y else 'wrong') if passed and rank<=.10/4 else 'held'
    alt,old,inside = score(q,omit,names)
    backup,new,ok = score(q,omit,omit)
    assert backup==alt and ok==inside and alt!=y
    pool = {k:[r for r in refs if r['label']==k and r['n']==q['n']] for k in names}
    reduced = {k:pool[k] for k in omit}
    category = {k for k,g in pool.items() if any(r['kind']==q['kind'] for r in g)}
    masked = int(ok and new<=.10/3)
    pair = int(masked and state=='right')
    row = dict(day=q['date'],clip=q['clip'],label=y,kind=q['kind'],mixed=q['mixed'],
               intact=state,winner=w,masked=masked,backup=alt,pair=pair,
               count=int(all(pool.values())),masked_count=int(all(reduced.values())),
               category=int(len(category)==4),
               contest=int(y in category and alt in category and len(category-{y})>=2),
               old_rank=old,new_rank=new,member=float(q['m'+alt]),inside=int(ok),
               old4=int(ok and old<=.10/4),old3=int(ok and old<=.10/3),
               new4=int(ok and new<=.10/4),new3=masked)
    audit.append(row)
    if not (pair and row['count']):
        continue
    for panel in ('all','unmixed'):
        if panel=='unmixed' and q['mixed']:
            continue
        for field in ('shape','duration'):
            a,b = [lookup[q['clip'],k,field,panel] for k in ('none',y)]
            assert a['winner']==y and b['winner']==alt
            before,after = verify(q,pool,field,a),verify(q,reduced,field,b)
            for rule in ('keep','acoustic'):
                u,v = float(a[rule]),float(b[rule])
                details.append(dict(day=q['date'],clip=q['clip'],label=y,backup=alt,kind=q['kind'],
                                    contest=row['contest'],panel=panel,field=field,rule=rule,
                                    before=before,after=after,right_only=u*(1-v),both=u*v,
                                    neither=(1-u)*(1-v),masked_only=(1-u)*v))
assert Counter(r['intact'] for r in audit)=={'right':72,'wrong':11,'held':54}
assert sum(r['masked'] for r in audit)==66
write('audit',audit)
write('pairs',details)
out = []
for by in ('all','day','label','kind','contest'):
    grouped = defaultdict(list)
    for r in details:
        grouped[r['panel'],r['field'],r['rule'],r.get(by,'all')].append(r)
    for (panel,field,rule,key),g in grouped.items():
        counts = {k:sum(r[k] for r in g) for k in ('right_only','both','neither','masked_only')}
        assert abs(sum(counts.values())-len(g))<1e-9
        out.append(dict(panel=panel,field=field,rule=rule,by=by,key=key,n=len(g),**counts))
write('summary',out)
assert all(r['new_rank']==1/38 and not r['new4'] for r in audit if r['pair'])
assert all(not r['old3'] for r in audit if r['pair'] and r['count'])
