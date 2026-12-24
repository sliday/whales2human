"""Global missing-name scores on overlapping chronological supports."""
import csv
from collections import Counter, defaultdict
from itertools import product
from math import dist
from pathlib import Path
from statistics import mean
import sys

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
sys.path.insert(0,str(here))
from id_newcaller_screen import screen

def write(label,records):
    with (here/f'id-newglobal-{label}.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=records[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)

batches,first,audit = screen(root/'S01/DominicaCodas.csv')

def center(v):
    return tuple(map(mean,zip(*v)))


history = defaultdict(lambda:defaultdict(list))



def credit(a,b):
    return .5 if abs(a-b)<=1e-12 else int(a>b)


def measure(x,choices,rivals):
    if len(choices)<2:
        return None,None,[]
    costs = {i:dist(x,v) for i,v in choices.items()}
    raw = min(costs.values())
    nearest = [i for i,v in costs.items() if v-raw<=1e-12]
    radii = [min(dist(rivals[i],v) for h,v in rivals.items() if h!=i)/2 for i in nearest]
    return raw,mean(raw/r for r in radii) if min(radii)>0 else None,nearest


units = {}
days = defaultdict(list)
for d,batch in batches.items():
    for (u,t,n),calls in batch.items():
        for w,x in calls:
            days[d,t,n].append((u,w,x))
queries,pairs = [],[]
offers = Counter()
metrics = ['shape','duration','shape_raw','duration_raw']
for (d,t,n),calls in sorted(days.items()):
    ref = history[t,n]
    for u,w,x in calls:
        assert units.setdefault(w,u)==u
    full = [{i:center([v[j] for v in group]) for i,group in ref.items()} for j in (0,1)]
    groups,add = defaultdict(list),defaultdict(list)
    for u,w,x in calls:
        status = 'known' if w in ref else 'first' if first[w]==d else 'other'
        local = [{i:v for i,v in g.items() if units[i]==u} for g in full]
        assert (w in ref)==(w in local[0])
        row = dict(day=d,kind=t,n=n,unit=u,name=w,status=status,size=len(ref),local_size=len(local[0]))
        for j,label in enumerate(metrics[:2]):
            raw,r,nearest = measure(x[j],full[j],full[j])
            if label=='shape' and r is not None and r<1:
                assert len(nearest)==1
                offers[nearest[0]==w]+=1
            row[label],row[label+'_raw']=r,raw
            row[label+'_cross'] = mean(int(units[i]!=u) for i in nearest) if nearest else None
            raw,r,orig = measure(x[j],local[j],local[j])
            row['local_'+label],row['local_'+label+'_raw'] = r,raw
            row['rival_'+label] = measure(x[j],local[j],full[j])[1]
        groups[w].append(row)
        add[w].append(x)
    valid = all(r[f] is not None for group in groups.values() for r in group for f in metrics[:2])
    for w,group in groups.items():
        u = units[w]
        local_valid = all(r['local_'+f] is not None for z,g in groups.items() if units[z]==u for r in g for f in metrics[:2])
        for r in group:
            r.update(valid=int(valid),local_valid=int(local_valid))
            queries.append(r)
    for a,b in product(sorted(groups.keys()-ref.keys()),sorted(groups.keys()&ref.keys())):
        A,B = groups[a],groups[b]
        same = units[a]==units[b]
        local = same and A[0]['local_valid']
        if not (valid or local):
            continue
        row = dict(day=d,kind=t,n=n,missing=a,enrolled=b,status=A[0]['status'],a_unit=units[a],b_unit=units[b],
                   same=int(same),local=int(local),valid=int(valid),nx=len(A),ny=len(B),comparisons=len(A)*len(B))
        for f in metrics+['local_'+m for m in metrics]+['rival_shape','rival_duration']:
            use = local if f.startswith(('local','rival')) else valid
            row[f] = mean(credit(x[f],y[f]) for x,y in product(A,B)) if use else ''
        pairs.append(row)
    for w,values in add.items():
        ref[w].append(tuple(center([x[j] for x in values]) for j in (0,1)))
assert len(queries)==2422
assert offers=={True:61,False:163},offers
assert sum(q['status']!='known' for q in queries)==952
write('queries',queries)
write('pairs',pairs)


def avg(sub,keys,f):
    if not keys:
        return mean(r[f] for r in sub)
    groups=defaultdict(list)
    for r in sub:
        groups[tuple(r[k] for k in keys[0])].append(r)
    return mean(avg(v,keys[1:],f) for v in groups.values())


def qkey(r,w):
    return r['day'],r['kind'],r['n'],r[w]


def report(panel,status,era,sub,omit=''):
    keys = {qkey(r,w) for r in sub for w in ('missing','enrolled')}
    Q = [r for r in queries if qkey(r,'name') in keys]
    assert len(Q)==sum({qkey(r,w):r[c] for r in sub for w,c in [('missing','nx'),('enrolled','ny')]}.values())
    row = dict(panel=panel,status=status,era=era,omit=omit,days=len({r['day'] for r in sub}),
               cells=len({(r['day'],r['kind'],r['n'],r['a_unit'] if panel in ('local','common','same') else '') for r in sub}),
               missing=sum(r['status']!='known' for r in Q),known=sum(r['status']=='known' for r in Q),
               missing_ids=len({r['missing'] for r in sub}),known_ids=len({r['enrolled'] for r in sub}),
               pairs=len({(r['missing'],r['enrolled']) for r in sub}),comparisons=sum(r['comparisons'] for r in sub))
    cell = ('kind','n','a_unit') if panel in ('local','common','same') else ('kind','n')
    for f in metrics+['local_'+m for m in metrics]+['rival_shape','rival_duration']:
        use = sub and all(r[f]!='' for r in sub)
        row[f+'_day'] = avg(sub,[('day',),cell],f) if use else ''
        row[f+'_pair'] = avg(sub,[('missing','enrolled'),('day',)],f) if use else ''
    for label in metrics[:2]:
        for role in ['missing','known']:
            vs = [r[label+'_cross'] for r in Q if (r['status']=='known')==(role=='known')]
            row[label+'_cross_'+role] = mean(vs) if vs and None not in vs else ''
    out.append(row)


out = []
global_rows = [r for r in pairs if r['valid']]
local_rows = [r for r in pairs if r['local']]
dates = {r['day'] for r in local_rows}
assert len(dates)==7 and sum(r['comparisons'] for r in local_rows)==1163
for panel,base in [('local',local_rows),('global',global_rows),
                   ('common',[r for r in global_rows if r['local']]),
                   ('same',[r for r in global_rows if r['same']]),
                   ('cross',[r for r in global_rows if not r['same']]),
                   ('new_dates',[r for r in global_rows if r['day'] not in dates]),
                   ('extra_old',[r for r in global_rows if r['day'] in dates and not r['local']]),
                   ('old_dates',[r for r in global_rows if r['day'] in dates])]:
    for status in ('all','first','other'):
        part = [r for r in base if status=='all' or status==r['status']]
        for era in ('all','early','late'):
            sub = [r for r in part if era=='all' or (r['day'].year<2011)==(era=='early')]
            report(panel,status,era,sub)
            if era=='all':
                for d in sorted({r['day'] for r in sub}):
                    report(panel,status,era,[r for r in sub if r['day']!=d],d)
write('summary',out)
