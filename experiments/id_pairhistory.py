"""Asynchronous earlier templates on shared 5R1 target dates."""
import csv
from collections import Counter, defaultdict
from datetime import datetime, date, timedelta
from hashlib import sha256
from math import dist
from pathlib import Path
from statistics import mean
import sys
import openpyxl

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
s = root/'S01/DominicaCodas.csv'
g = root/'S24G/gero2016_identity_cues_ici.xlsx'
assert sha256(s.read_bytes()).hexdigest()=='53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'
assert sha256(g.read_bytes()).hexdigest()=='832718e7a5802bfcd050b1146c04efff6baa59dd752018847f8c37b57d6ad6bc'
pool = '6070/6068'


def write(label,records):
    with (here/f'id-pairhistory-{label}.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=records[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)


def archive(records,workbook):
    keyed,duplicates,first = defaultdict(list),Counter(),{}
    for r in records:
        if workbook:
            day = date(1899,12,30)+timedelta(days=int(r['Date']))
            w = str(r['WhaleID'])
            kind = r['CodaName']
            unit = 'ADFJNRTUV'[int(r['Unit'])-1]
        else:
            day = datetime.strptime(r['Date'].replace('-','/'),'%d/%m/%Y').date()
            w,kind,unit = r['IDN'],r['CodaType'],r['Unit']
        first[w] = min(first.get(w,day),day)
        kind = kind.upper()
        n = int(r['nClicks'])
        fields = ['Length' if workbook else 'Duration']+[f'ICI{i}' for i in range(1,10)]
        values = tuple(float(r[x] or 0) for x in fields)
        key = (day,n,*(round(v,4) for v in values))
        keyed[key].append((w,kind,unit,values))
        duplicates[day,key[3:2+n]] += 1
    return keyed,duplicates,first


with s.open(encoding='utf-8-sig') as f:
    left,lc,lf = archive(csv.DictReader(f),False)
book = openpyxl.load_workbook(g,read_only=True,data_only=True)
sheet = iter(book.active.values)
header = next(sheet)
right,rc,rf = archive((dict(zip(header,v)) for v in sheet),True)
book.close()
from itertools import combinations,product
panels = defaultdict(lambda:defaultdict(lambda:defaultdict(lambda:defaultdict(list))))


def eligible(key,v,copies):
    d,n,t,*g = key
    w,k,u,x = v
    return (n==5 and k=='5R1' and t>0 and min(g[:4])>0 and copies[d,tuple(g[:4])]==1
            and len(u)==1 and u.isalpha() and len(w)==4 and w.isdigit() and int(w)>0)
def credit(margin):
    return .5 if abs(margin)<=1e-12 else float(margin>0)


def center(x):
    return tuple(map(mean,zip(*x)))


def score(A,B,X,Y,j):
    p,q = (center([v[j] for v in rows]) for rows in [A,B])
    mx = [dist(v[j],q)**2-dist(v[j],p)**2 for v in X]
    my = [dist(v[j],p)**2-dist(v[j],q)**2 for v in Y]
    return (mean(credit(x+y) for x,y in product(mx,my)),
            (mean(map(credit,mx))+mean(map(credit,my)))/2)


for release,source,copies in [('S01',left,lc),('S24G',right,rc)]:
    for key,items in source.items():
        d,n,t,*g = key
        for v in items:
            if eligible(key,v,copies):
                w,k,u,x = v
                panels[release][u][w][d].append((tuple(i/sum(g[:4]) for i in g[:4]),(t,)))

support,cells,summary = [],[],[]
metrics = ['shape','duration','shape_single','duration_single']
for release,units in panels.items():
    samples = defaultdict(list)
    for u,names in sorted(units.items()):
        for a,b in combinations(sorted(names),2):
            days = sorted(names[a].keys() & names[b].keys())
            for i,d in enumerate(days):
                ea,eb = [max((t for t in names[w] if t<d),default=None) for w in [a,b]]
                X,Y = names[a][d],names[b][d]
                target = dict(source=release,unit=u,pair=a+'_'+b,late=d,nx=len(X),ny=len(Y),
                              disjoint=int(not ({a,b}&{'5562','6058'})),shared=i)
                status = 'common' if i else 'new' if ea and eb else 'missing'
                support.append(dict(**target,status=status,last_a=ea,last_b=eb,
                                    difference=abs((ea-eb).days) if ea and eb else ''))
                if not ea or not eb:
                    continue
                choices = [(status,ea,eb)]
                if i:
                    choices.extend(('original',t,t) for t in days[:i])
                    choices.append(('last_shared',days[i-1],days[i-1]))
                for group,da,db in choices:
                    assert max(da,db)<d
                    A,B = names[a][da],names[b][db]
                    r = dict(**target,group=group,early_a=da,early_b=db,na=len(A),nb=len(B),
                             difference=abs((da-db).days))
                    for j,key in enumerate(['shape','duration']):
                        r[key],r[key+'_single'] = score(A,B,X,Y,j)
                    cells.append(r)
                    samples[group].append(r)
                    if group in ('common','new'):
                        samples['latest'].append(r)
                    if group=='new' and target['disjoint']:
                        samples['new_disjoint'].append(r)
    for group in ('original','original_balanced','last_shared','common','new','new_disjoint','latest'):
        sub = samples['original' if group=='original_balanced' else group]
        by_day = defaultdict(lambda:defaultdict(list))
        for idx,r in enumerate(sub):
            by_day[r['late']][r['pair'] if group=='original_balanced' else idx].append(r)
        srow = dict(source=release,group=group,cells=len(sub),days=len(by_day),
                    targets=len({(r['pair'],r['late'],r['unit']) for r in sub}),
                    pairs=len({r['pair'] for r in sub}),units=' '.join(sorted({r['unit'] for r in sub})))
        for key in metrics:
            srow[key] = mean(mean(mean(r[key] for r in bundle) for bundle in day.values())
                             for day in by_day.values()) if sub else ''
        summary.append(srow)
assert all(r['cells']==8 for r in summary if r['group']=='original')
write('support',support)
write('cells',cells)
write('summary',summary)
