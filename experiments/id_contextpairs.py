"""Compare singles and pooled late targets. Loader adapted from contextheld."""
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
    with (here/f'id-contextpairs-{label}.csv').open('w',newline='') as f:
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
                r[label] = mean(scores)
                r[label+'_ties'] = scores.count(.5)
                r[label+'_pooled'] = credit(p,q,center(X),center(Y))
            cells.append(r)
write('cells',cells)


def avg(sub,key,field):
    grouped = defaultdict(list)
    for r in sub:
        grouped[r[key]].append(r[field])
    return round(mean(mean(v) for v in grouped.values()),8)


out = []
def report(panel,split,value,sub):
    if not sub:
        return
    used = {(r['unit'],r['kind'],r['n'],name,r[d]):r[count]
            for r in sub for name,side in zip(r['pair'].split('_'),('ax','by'))
            for d,count in zip(('early','late'),('n'+side[0],'n'+side[1]))}
    r = dict(panel=panel,split=split,value=value,cells=len(sub),calls=sum(used.values()),
             targets=sum(v['nx']*v['ny'] for v in sub),pairs=len({v['pair'] for v in sub}),
             days=len({v['late'] for v in sub}),ids=len({a[3] for a in used}))
    for field in ('shape','duration','shape_pooled','duration_pooled'):
        r[field]=avg(sub,'late',field)
        r[field+'_by_pair']=avg(sub,'pair',field)
    out.append(r)


for panel,base in [('all',cells),('dense',[r for r in cells if r['dense']])]:
    report(panel,'all','all',base)
    for key in ('late','early','pair','unit','kind'):
        for v in sorted({r[key] for r in base}):
            report(panel,key,v,[r for r in base if r[key]==v])
    for d in sorted({r[key] for r in base for key in ('early','late')}):
        report(panel,'omit_day',d,[r for r in base if d not in (r['early'],r['late'])])
    for w in sorted({s for r in base for s in r['pair'].split('_')}):
        report(panel,'omit_id',w,[r for r in base if w not in r['pair'].split('_')])
write('summary',out)
for r in out:
    if r['split'] in ('all','unit','kind'):
        print(*r.values())
for key in ('omit_day','omit_id'):
    vals = [r for r in out if r['split']==key and r['panel']=='all']
    for col in ('shape','duration','gap'):
        scores = [r[col] if col!='gap' else r['shape']-r['duration'] for r in vals]
        print(key,col,len(vals),min(scores),max(scores))

# Post hoc provenance check for the discrepancy in the dense duration baseline.
from contextlib import redirect_stdout
from io import StringIO
sys.path.insert(0,str(here))
import id_verification as old
with redirect_stdout(StringIO()):
    source = old.load(Path(sys.argv[1])/'S01/DominicaCodas.csv')
    previous = list(old.trials(source))
print('S01 #1201',old.summary(previous))
baseline = {(a,b,d,e):tuple(map(old.credit,v)) for a,b,d,e,v in previous}
for r in cells:
    if not r['dense']:
        continue
    idx = {3:'F',4:'J',8:'U'}[r['unit']],tuple(r['pair'].split('_')),r['early'],r['late']
    before = baseline.pop(idx)
    now = r['shape_pooled'],r['duration_pooled']
    if before!=now:
        print('pooled changed',idx,before,now)
assert not baseline
for d,a,b,k,n,u in [(date(2005,2,3),'5561','5727','1+1+3',5,3),
                    (date(2010,2,11),'5562','6058','5R1',5,8)]:
    for name in (a,b):
        for label,values in [('S24G',[v[1][0] for v in catalog[u,k,n][name][d]]),
                             ('S01',[v[-1] for v in source[({3:'F',8:'U'}[u],k,n),d,name]])]:
            print('duration audit',label,d,name,len(values),round(mean(values),6))
