"""Within-gallery distance AUC for natural missing names."""
import csv
from collections import defaultdict
from math import dist
from itertools import product
from statistics import mean
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
sys.path.insert(0,str(here))
from id_newcaller_screen import screen

def write(label,records):
    with (here/f'id-newcaller-{label}.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=records[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)

batches,first,audit = screen(root/'S01/DominicaCodas.csv')
write('screen',audit)

def center(v):
    return tuple(map(mean,zip(*v)))


history = defaultdict(lambda:defaultdict(list))



def scores(x,templates):
    costs = {i:dist(x,v) for i,v in templates.items()}
    raw = min(costs.values())
    nearest = [i for i,v in costs.items() if v-raw<=1e-12]
    radii = [min(dist(templates[i],v) for h,v in templates.items() if h!=i)/2 for i in nearest]
    return raw,mean(raw/r for r in radii) if min(radii)>0 else None


def credit(a,b):
    return .5 if abs(a-b)<=1e-12 else int(a>b)


metrics = ('shape','duration','shape_raw','duration_raw')
queries,pairs = [],[]
seen = set()
for d,batch in sorted(batches.items()):
    for (u,t,n),calls in batch.items():
        ref = history[u,t,n]
        templates = [{i:center([v[j] for v in group]) for i,group in ref.items()} for j in (0,1)]
        byname = defaultdict(list)
        add = defaultdict(list)
        for w,x in calls:
            status = 'known' if w in ref else 'first' if first[w]==d else 'other'
            r = dict(day=d,unit=u,kind=t,n=n,name=w,status=status,first_eligible=int(w not in seen),
                     size=len(ref),roster='_'.join(sorted(ref)))
            for j,label in enumerate(metrics[:2]):
                raw,ratio = scores(x[j],templates[j]) if len(ref)>=2 else (None,None)
                r[label]=ratio
                r[label+'_raw']=raw
            byname[w].append(r)
            add[w].append(x)
        enrolled = sorted(byname.keys() & ref.keys())
        missing = sorted(byname.keys() - ref.keys())
        valid = len(ref)>=2 and all(r['shape'] is not None and r['duration'] is not None
                                    for group in byname.values() for r in group)
        for group in byname.values():
            for r in group:
                r.update(valid=int(valid),mixed=int(bool(valid and enrolled and missing)))
                queries.append(r)
        if valid:
            for a,b in product(missing,enrolled):
                A,B = byname[a],byname[b]
                row = dict(day=d,unit=u,kind=t,n=n,size=len(ref),missing=a,enrolled=b,
                           status=A[0]['status'],nx=len(A),ny=len(B),comparisons=len(A)*len(B))
                for f in metrics:
                    row[f] = mean(credit(x[f],y[f]) for x,y in product(A,B))
                pairs.append(row)
        for w,values in add.items():
            ref[w].append(tuple(center([x[j] for x in values]) for j in (0,1)))
    seen.update(w for group in batch.values() for w,_ in group)
assert len(queries)==2422 and sum(r['size']>=2 for r in queries)==1752
write('queries',queries)
write('pairs',pairs)


def cell(r):
    return (r['day'],r['unit'],r['kind'],r['n'])


def average(rows,keys,f):
    if not keys:
        return mean(r[f] for r in rows)
    bins = defaultdict(list)
    for row in rows:
        bins[keys[0](row)].append(row)
    return mean(average(sub,keys[1:],f) for sub in bins.values())


def report(scope,value,sub):
    slots = lambda r:(r['missing'],r['enrolled'])
    date_key = lambda r:r['day']
    distinct = {(cell(r),r[key]):r[count] for r in sub for key,count in [('missing','nx'),('enrolled','ny')]}
    row = dict(panel=panel,scope=scope,value=value,dates=len({r['day'] for r in sub}),
               cells=len({cell(r) for r in sub}),calls=sum(distinct.values()),
               missing=len({r['missing'] for r in sub}),known=len({r['enrolled'] for r in sub}),
               id_pairs=len({slots(r) for r in sub}),comparisons=sum(r['comparisons'] for r in sub))
    for f in metrics:
        row[f+'_day'] = average(sub,[date_key,cell],f) if sub else ''
        row[f+'_pair'] = average(sub,[slots,date_key],f) if sub else ''
        row[f+'_pool'] = sum(r[f]*r['comparisons'] for r in sub)/row['comparisons'] if sub else ''
    summary.append(row)


summary,coverage = [],[]
for panel in ('all','first','other'):
    sub = [v for v in pairs if panel=='all' or v['status']==panel]
    report('all','all',sub)
    for key in ('day','unit','kind'):
        for value in sorted({r[key] for r in sub}):
            report(key,value,[r for r in sub if r[key]==value])
            if key=='day':
                report('omit_day',value,[r for r in sub if r[key]!=value])
    for w in sorted({r[key] for key in ('missing','enrolled') for r in sub}):
        report('omit_id',w,[r for r in sub if w not in [r['missing'],r['enrolled']]])
for status in ['all','known','first','other']:
    subset = [r for r in queries if status=='all' or r['status']==status]
    for label,part in [('all',subset),('competitive',[r for r in subset if r['size']>=2]),
                       ('valid',[r for r in subset if r['valid']]),('mixed',[r for r in subset if r['mixed']])]:
        coverage.append(dict(status=status,level=label,queries=len(part),dates=len({r['day'] for r in part}),
                        ids=len({r['name'] for r in part}),cells=len({cell(r) for r in part})))
write('summary',summary)
write('coverage',coverage)
