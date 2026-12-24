"""Individual decisions using contextpairs cells and paired reference scores."""
from collections import Counter, defaultdict
from datetime import date, timedelta
from hashlib import sha256
from math import dist, isclose
from itertools import combinations, product
from pathlib import Path
from statistics import mean
import csv
import sys
import openpyxl

here = Path(__file__).resolve().parent
path = Path(sys.argv[1])/'S24G/gero2016_identity_cues_ici.xlsx'
assert sha256(path.read_bytes()).hexdigest()=='832718e7a5802bfcd050b1146c04efff6baa59dd752018847f8c37b57d6ad6bc'
book = openpyxl.load_workbook(path,read_only=True,data_only=True)
sheet = iter(book.active.values)
header = next(sheet)
pool = '6070/6068'
rows = []
copies = Counter()
first = {}
for v in sheet:
    r = dict(zip(header,v))
    day = date(1899,12,30)+timedelta(days=int(r['Date']))
    name = str(r['WhaleID'])
    n = int(r['nClicks'])
    key = (int(r['Unit']),r['CodaName'],n)
    gaps = tuple(round(float(r[f'ICI{i}']),4) for i in range(1,n))
    duration = round(float(r['Length']),4)
    copies[day,gaps]+=1
    first[name] = min(first.get(name,day),day)
    rows.append((day,name,key,gaps,duration))
book.close()
assert len(rows)==4116 and len(first)==18
pool_days = {d for d,w,*_ in rows if w==pool}
assert len(pool_days)==5


def write(label,records):
    with (here/f'id-pairblind-{label}.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=records[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)


def center(v):
    return tuple(map(mean,zip(*v)))

catalog = defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
for day,w,key,g,t in rows:
    u,k,n = key
    if not (len(w)==4 and w.isdigit() and int(w)>0 and k and k!='NOISE'):
        continue
    if 3<=n<=10 and t>0 and min(g)>0 and copies[day,g]==1:
        catalog[key][w][day].append((tuple(x/sum(g) for x in g),(t,)))


def credit(a,b,x,y):
    delta = (dist(a,y)**2+dist(b,x)**2)-(dist(a,x)**2+dist(b,y)**2)
    dot = 2*sum((p-q)*(r-s) for p,q,r,s in zip(a,b,x,y))
    assert isclose(delta,dot,abs_tol=1e-13)
    assert (abs(delta)<=1e-12)==(abs(dot)<=1e-12)
    return .5 if abs(delta)<=1e-12 else float(delta>0)


cells = []
for (u,k,n),ids in sorted(catalog.items()):
    for a,b in combinations(sorted(ids),2):
        for early,late in combinations(sorted(ids[a].keys() & ids[b].keys()),2):
            groups = [ids[w][d] for d,w in product([early,late],[a,b])]
            sizes = list(map(len,groups))
            r = dict(unit=u,kind=k,n=n,pair=a+'_'+b,early=early,late=late,
                     na=sizes[0],nb=sizes[1],nx=sizes[2],ny=sizes[3],
                     dense=int(min(sizes)>=2 and (late-early).days>=2))
            for j,label in enumerate(('shape','duration')):
                A,B,X,Y = [[v[j] for v in group] for group in groups]
                p,q = center(A),center(B)
                scores = [credit(p,q,x,y) for x,y in product(X,Y)]
                def recall(values,own,rival):
                    margins = [dist(x,rival)**2-dist(x,own)**2 for x in values]
                    return mean(.5 if abs(m)<=1e-12 else float(m>0) for m in margins)
                ra,rb = recall(X,p,q),recall(Y,q,p)
                r[label] = (ra+rb)/2
                r[label+'_a'] = ra
                r[label+'_b'] = rb
                r[label+'_forced'] = mean(scores)
                r[label+'_favored'] = .5+abs(ra-rb)/2
                r[label+'_same'] = ra*(1-rb)+rb*(1-ra)
            r['group_type'] = 'ADFJNRTUV'[u-1]+'_'+k
            cells.append(r)
assert len(cells)==42
write('cells',cells)


def avg(sub,key,field):
    grouped = defaultdict(list)
    for r in sub:
        grouped[r[key]].append(r[field])
    return mean(mean(v) for v in grouped.values())


out = []
def report(panel,split,value,sub):
    targets = {(r['unit'],r['kind'],r['n'],name,r['late']):r[count]
               for r in sub for name,count in zip(r['pair'].split('_'),('nx','ny'))}
    record = dict(panel=panel,split=split,value=value,cells=len(sub),
                  late_calls=sum(targets.values()),pairs=len({r['pair'] for r in sub}),
                  days=len({r['late'] for r in sub}),ids=len({a[3] for a in targets}))
    for label in ('shape','duration'):
        for suffix in ('','_forced','_favored','_same'):
            field = label+suffix
            record[field] = round(avg(sub,'late',field),8) if sub else ''
        record[label+'_pair'] = round(avg(sub,'pair',label),8) if sub else ''
    record['gap'] = round(record['shape']-record['duration'],8) if sub else ''
    out.append(record)


names = []
for panel,base in [('all',cells),('U_5R1',[r for r in cells if r['group_type']=='U_5R1'])]:
    report(panel,'all','all',base)
    for key in ('late','pair','unit','kind','group_type'):
        for v in sorted({r[key] for r in base}):
            report(panel,key,v,[r for r in base if r[key]==v])
    for d in sorted({r[key] for r in base for key in ('early','late')}):
        report(panel,'omit_day',d,[r for r in base if d not in (r['early'],r['late'])])
    for w in sorted({s for r in base for s in r['pair'].split('_')}):
        report(panel,'omit_id',w,[r for r in base if w not in r['pair'].split('_')])
        linked = []
        for r in base:
            for name,side in zip(r['pair'].split('_'),'ab'):
                if name==w:
                    linked.append(dict(late=r['late'],shape=r['shape_'+side],
                                       duration=r['duration_'+side]))
        names.append(dict(panel=panel,name=w,cells=len(linked),days=len({r['late'] for r in linked}),
                          shape=avg(linked,'late','shape'),duration=avg(linked,'late','duration')))
assert round(out[0]['shape_forced'],4)==.7019 and round(out[0]['duration_forced'],4)==.6265
write('summary',out)
write('names',names)
