"""Use the nearest template historical daily RMS scatter."""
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
    with (here/f'id-newscatter-{label}.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=records[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)

batches,first,audit = screen(root/'S01/DominicaCodas.csv')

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


def scaled(x,templates,history,j):
    if len(templates)<2:
        return 'small','',0,None,None
    costs = sorted((dist(x,v),i) for i,v in templates.items())
    best,w = costs[0]
    if costs[1][0]-best<=1e-12:
        return 'tie','',0,None,None
    days = [v[j] for v in history[w]]
    if len(days)<3:
        return 'few',w,len(days),None,None
    scale = mean(dist(v,center(days[:i]+days[i+1:]))**2 for i,v in enumerate(days))**.5
    if scale<=1e-12:
        return 'zero',w,len(days),scale,None
    return 'ok',w,len(days),scale,best/scale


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
                state,i,count,scale,value = scaled(x[j],templates[j],ref,j)
                r[label+'_reason']=state
                r[label+'_nearest']=i
                r[label+'_days']=count
                r[label+'_scale']=scale
                r[label+'_scaled']=value
            byname[w].append(r)
            add[w].append(x)
        enrolled = sorted(byname.keys() & ref.keys())
        missing = sorted(byname.keys() - ref.keys())
        valid = len(ref)>=2 and all(r['shape'] is not None and r['duration'] is not None
                                    for group in byname.values() for r in group)
        for method in ('main','both'):
            keep = {w:[r for r in group if valid and r['shape_reason']=='ok'
                       and (method=='main' or r['duration_reason']=='ok')] for w,group in byname.items()}
            mixed = bool(any(keep[w] for w in missing) and any(keep[w] for w in enrolled))
            for w,group in byname.items():
                for r in group:
                    r['valid']=int(valid)
                    r['original_mixed']=int(bool(valid and enrolled and missing))
                    r[method]=int(r in keep[w])
                    r[method+'_mixed']=int(mixed and r[method])
            for a,b in product(missing,enrolled):
                A,B = keep[a],keep[b]
                if not A or not B:
                    continue
                row = dict(method=method,day=d,unit=u,kind=t,n=n,size=len(ref),missing=a,enrolled=b,
                           status=A[0]['status'],nx=len(A),ny=len(B),comparisons=len(A)*len(B))
                for f in (*metrics,'shape_scaled','duration_scaled'):
                    row[f] = (mean(credit(x[f],y[f]) for x,y in product(A,B))
                              if method=='both' or f!='duration_scaled' else '')
                pairs.append(row)
        queries.extend(r for group in byname.values() for r in group)
        for w,values in add.items():
            ref[w].append(tuple(center([x[j] for x in values]) for j in (0,1)))
    seen.update(w for group in batch.values() for w,_ in group)
assert len(queries)==2422 and sum(r['size']>=2 for r in queries)==1752
assert sum(r['original_mixed'] for r in queries)==218
assert sum(r['status']!='known' for r in queries)==952
write('queries',queries)
if pairs:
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
    row = dict(method=method,panel=panel,scope=scope,value=value,dates=len({r['day'] for r in sub}),
               cells=len({cell(r) for r in sub}),calls=sum(distinct.values()),
               missing=len({r['missing'] for r in sub}),known=len({r['enrolled'] for r in sub}),
               id_pairs=len({slots(r) for r in sub}),comparisons=sum(r['comparisons'] for r in sub))
    for f in (*metrics,'shape_scaled','duration_scaled'):
        valid = sub and (method=='both' or f!='duration_scaled')
        row[f+'_day'] = average(sub,[date_key,cell],f) if valid else ''
        row[f+'_pair'] = average(sub,[slots,date_key],f) if valid else ''
    summary.append(row)


summary,coverage = [],[]
for method in ('main','both'):
    for panel in ('all','first','other'):
        sub = [v for v in pairs if v['method']==method and (panel=='all' or v['status']==panel)]
        report('all','all',sub)
        for day in sorted({v['day'] for v in sub}):
            report('day',day,[r for r in sub if r['day']==day])
            report('omit_day',day,[r for r in sub if r['day']!=day])
for status in ('all','known','missing','first','other','5586'):
    subset = [r for r in queries if status=='all' or r['status']==status or r['name']==status
              or (status=='missing' and r['status']!='known')]
    for label,part in [('all',subset),('competitive',[r for r in subset if r['size']>=2]),
                       ('valid',[r for r in subset if r['valid']]),
                       *[(key,[r for r in subset if r[key]]) for key in
                         ('original_mixed','main','main_mixed','both','both_mixed')]]:
        coverage.append(dict(status=status,level=label,queries=len(part),dates=len({r['day'] for r in part}),
                        ids=len({r['name'] for r in part}),cells=len({cell(r) for r in part}),
                        one_day=sum(r['shape_days']==1 for r in part),two_days=sum(r['shape_days']==2 for r in part),
                        ties=sum(r['shape_reason']=='tie' for r in part),zero=sum(r['shape_reason']=='zero' for r in part)))
write('summary',summary)
write('coverage',coverage)
