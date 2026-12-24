"""Conservative interval bounds on contextpairs with shared click endpoints."""
from collections import defaultdict
from contextlib import redirect_stdout
import csv
from functools import lru_cache
from hashlib import sha256
from io import StringIO
from itertools import product
from pathlib import Path
import runpy
from statistics import mean
import sys
import tempfile

here = Path(__file__).resolve().parent
script = Path(sys.argv[2])
assert sha256(script.read_bytes()).hexdigest()=='b08f65a20c095df54b48f0fe62c1418ecd4dd7318a049138811d4b7e0cd8d835'
sys.path.insert(0,str(here))
with tempfile.TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
    replay = Path(tmp)/script.name
    replay.write_bytes(script.read_bytes())
    g = runpy.run_path(str(replay))
root = Path(sys.argv[1])/'S24G'
for file,pin in [('PMC4736920.1.xml','2a285ae455236f94ba518ca31cc76132c703c0460b99a265c650202bf14e13c9'),
                 ('rsos150372supp1.docx','f4d190f76daeb71f4dce4dafe83b3bd1fc0b9ee2654453560f5b4b520db76736')]:
    assert sha256((root/file).read_bytes()).hexdigest()==pin
panels = {'5R1':[], '1+1+3':[]}
bundles = defaultdict(list)
for d,w,(u,k,n),v,t in g['rows']:
    if k in panels and n==5 and g['copies'][d,v]==1 and min(v)>0 and t>0:
        bundles[u,k,w,d].append(tuple(round(x*10_000)*100 for x in v))
for r in g['cells']:
    if r['kind'] in panels:
        assert r['n']==5
        panels[r['kind']].append(r)


def write(name,data):
    with (here/f'id-pairprecision-{name}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=data[0],lineterminator='\n')
        out.writeheader()
        out.writerows(data)


def keys(r):
    return [(r['unit'],r['kind'],w,r[d]) for d in ('early','late') for w in r['pair'].split('_')]


# Check original workbook values independently of contextpairs rounding.
import openpyxl
raw = openpyxl.load_workbook(g['path'],read_only=True,data_only=True)
sheet = iter(raw.active.values)
header = next(sheet)
for v in sheet:
    row = dict(zip(header,v))
    for j in range(1,int(row['nClicks'])):
        x = float(row[f'ICI{j}'])*10000
        assert abs(x-round(x))<1e-8
raw.close()
grid = []
for k,base in panels.items():
    used = {key for r in base for key in keys(r)}
    for year in sorted({key[-1].year for key in used}):
        rows = [v for key in used if key[-1].year==year for v in bundles[key]]
        grid.append(dict(kind=k,year=year,calls=len(rows),whole_ms=sum(all(x%1000==0 for x in v)
                         for v in rows),gaps=4*len(rows),fractional_ms=sum(x%1000!=0 for v in rows for x in v),
                         shortest_us=min(map(min,rows))))
write('grid',grid)

S = 10**15
EPS = S*S//10**12


@lru_cache(None)
def box(v,bound):
    assert min(v)>2*bound
    low,high = [S]*4,[0]*4
    for z in product((-bound,bound),repeat=5):
        gaps = [v[i]+z[i+1]-z[i] for i in range(4)]
        total = sum(gaps)
        assert total==sum(v)+z[4]-z[0]
        for j,x in enumerate(gaps):
            low[j] = min(low[j],S*x//total)
            high[j] = max(high[j],-((-S*x)//total))
    return tuple(zip(low,high))


def template(rows,bound):
    n = len(rows)
    return tuple((sum(a for a,b in col)//n,-((-sum(b for a,b in col))//n))
                 for col in zip(*(box(row,bound) for row in rows)))


def subtract(x,y):
    return tuple((a-d,b-c) for (a,b),(c,d) in zip(x,y))


def decision(ref,x,y):
    low = high = 0
    for (a,b),(c,d) in zip(ref,subtract(x,y)):
        p = a*c,a*d,b*c,b*d
        low+=2*min(p)
        high+=2*max(p)
    if low>EPS:
        return 'right'
    if high< -EPS:
        return 'wrong'
    if low>=-EPS and high<=EPS:
        return 'tie'
    return 'open'


results = []
for base in panels.values():
    for r in base:
        A,B,X,Y = [bundles[key] for key in keys(r)]
        assert list(map(len,(A,B,X,Y)))==[r[k] for k in ('na','nb','nx','ny')]
        reference = {}
        for radius in (0,50,100,500,1000,2000):
            for mode in ('both','late'):
                early = radius if mode=='both' else 0
                ref = subtract(template(A,early),template(B,early))
                stats = dict(right=0,wrong=0,tie=0,open=0)
                for i,(x,y) in enumerate(product(X,Y)):
                    status = decision(ref,box(x,radius),box(y,radius))
                    if radius==0:
                        reference[i] = status
                    assert status in ('open',reference[i])
                    stats[status]+=1
                n = len(X)*len(Y)
                lower = (stats['right']+.5*stats['tie'])/n
                upper = lower+stats['open']/n
                if radius==0:
                    assert not stats['open'] and lower==r['shape']
                results.append(dict(**{k:r[k] for k in ('unit','kind','pair','early','late')},
                                    us=radius,mode=mode,n=n,**stats,observed=r['shape'],
                                    stable=1-stats['open']/n,lower=lower,upper=upper))
write('cells',results)
groups = defaultdict(list)
for r in results:
    names = [r['kind']]
    if r['kind']=='1+1+3':
        names.append({3:'F',4:'J'}[r['unit']])
    elif r['pair']!='5562_6058':
        names.append('5R1_others')
    for name in names:
        for d in ('all',r['late'].isoformat()):
            groups[name,r['mode'],r['us'],d].append(r)
summary = []
for (name,mode,radius,d),rows in sorted(groups.items()):
    summary.append(dict(panel=name,mode=mode,us=radius,target=d,cells=len(rows),
                        **{k:sum(r[k] for r in rows) for k in ('n','right','wrong','tie','open')},
                        **{k:g['avg'](rows,'late',k) for k in ('observed','stable','lower','upper')}))
write('summary',summary)
