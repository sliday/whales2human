"""Shared and native U 5R1 panels across S01 and S24G."""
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
    with (here/f'id-paircross-{label}.csv').open('w',newline='') as f:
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
audit = defaultdict(Counter)
changes = Counter()
panels = defaultdict(lambda:defaultdict(lambda:defaultdict(lambda:defaultdict(list))))


def eligible(key,v,copies):
    d,n,t,*g = key
    w,k,u,x = v
    return (n==5 and k=='5R1' and t>0 and min(g[:4])>0 and copies[d,tuple(g[:4])]==1
            and len(u)==1 and u.isalpha() and len(w)==4 and w.isdigit() and int(w)>0)


for label,source,target,dups,other in [('S01',left,right,lc,rc),('S24G',right,left,rc,lc)]:
    for key,items in source.items():
        d,n,t,*g = key
        for v in items:
            w,k,u,x = v
            if n!=5 or k!='5R1':
                continue
            valid = eligible(key,v,dups)
            matches = target.get(key,[])
            unique = len(items)==len(matches)==1
            z,a,h,y = matches[0] if unique else ('','','',())
            exact = unique and max(abs(i-j) for i,j in zip(x,y))<=1e-12
            shared = exact and (z,a,h)==(w,k,u) and valid and eligible(key,matches[0],other)
            for screen in ['raw']+(['eligible'] if valid else []):
                for scope in ['all',u or 'empty']:
                    audit[label,scope,screen].update(calls=1,missing=int(not matches),
                        ambiguous=int(bool(matches) and not unique),unique=int(unique),exact=int(exact),
                        unit_same=int(exact and u==h),kind=int(exact and k==a),name=int(exact and w==z),
                        agree=int(exact and (z,a,h)==(w,k,u)),shared=int(shared))
            if valid:
                changes[label,u,d,w,h,a,z,'common' if shared else 'unique' if unique else 'unlinked']+=1
                for view in ['full']+(['common'] if shared else []):
                    panels[label,view][u][w][d].append((tuple(i/sum(g[:4]) for i in g[:4]),(t,)))
write('links',[dict(source=l,unit=u,screen=s,**v) for (l,u,s),v in sorted(audit.items())])
write('annotations',[dict(source=l,unit=u,day=d,name=w,other_unit=h,other_type=a,other_id=z,
                          link=status,calls=v) for (l,u,d,w,h,a,z,status),v in sorted(changes.items())])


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


cells,days,support,summary = [],[],[],[]
for (label,view),units in sorted(panels.items()):
    for u,names in sorted(units.items()):
        index = dict(source=label,view=view,unit=u)
        rows = []
        for w,dates in sorted(names.items()):
            for d,X in sorted(dates.items()):
                days.append(dict(**index,name=w,day=d,calls=len(X)))
        for a,b in combinations(sorted(names),2):
            dates = sorted(names[a].keys() & names[b].keys())
            support.append(dict(**index,pair=a+'_'+b,dates=len(dates),shared=' '.join(map(str,dates))))
            for e,l in combinations(dates,2):
                groups = [names[w][d] for d,w in product([e,l],[a,b])]
                r = dict(**index,pair=a+'_'+b,early=e,late=l,counts=' '.join(str(len(v)) for v in groups))
                for j,key in enumerate(['shape','duration']):
                    r[key],r[key+'_single'] = score(*groups,j)
                rows.append(r)
        cells.extend(rows)
        for group in ['all','other_pairs','disjoint']:
            sub = [r for r in rows if group=='all' or
                   (group=='other_pairs' and r['pair']!='5562_6058') or
                   (group=='disjoint' and not {'5562','6058'}.intersection(r['pair'].split('_')))]
            dates = sorted({r['late'] for r in sub})
            used = {(w,r[key]) for r in sub for w in r['pair'].split('_') for key in ['early','late']}
            totals = dict(**index,subset=group,unit_ids=len(names),unit_dates=len({d for v in names.values() for d in v}),
                          unit_calls=sum(len(x) for v in names.values() for x in v.values()),
                          used=sum(len(names[w][d]) for w,d in used),pairs=len({r['pair'] for r in sub}),
                          cells=len(sub),late_dates=len(dates))
            for key in ('shape','duration','shape_single','duration_single'):
                totals[key] = mean(mean(r[key] for r in sub if r['late']==d) for d in dates) if sub else ''
            summary.append(totals)
assert [dict(r,source='') for r in cells if r['source']=='S01' and r['view']=='common']==[
    dict(r,source='') for r in cells if r['source']=='S24G' and r['view']=='common']
write('cells',cells)
write('days',days)
write('support',support)
write('summary',summary)
native = next(r for r in summary if (r['source'],r['view'],r['unit'],r['subset'])==('S24G','full','U','all'))
assert native['cells']==8 and round(native['shape'],8)==.94015485 and round(native['shape_single'],8)==.88869048
