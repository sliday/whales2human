"""Open 5R1 name rosters by date and unit."""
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


def write(label,records):
    with (here/f'id-pairnovel-{label}.csv').open('w',newline='') as f:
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
def eligible(key,v,copies):
    d,n,t,*g = key
    w,k,u,x = v
    return (n==5 and k=='5R1' and t>0 and min(g[:4])>0 and copies[d,tuple(g[:4])]==1
            and len(u)==1 and u.isalpha() and len(w)==4 and w.isdigit() and int(w)>0)
def center(x):
    return tuple(map(mean,zip(*x)))


def decide(x,templates,w,u,units):
    costs = {i:dist(x,v)**2 for i,v in templates.items()}
    best = min(costs.values(),default=None)
    winners = [i for i,v in costs.items() if v-best<=1e-12]
    hit = int(w in winners)/len(winners) if winners else 0
    cross = mean(int(u not in units[i]) for i in winners) if winners else 0
    issued = False
    if len(templates)>=2 and len(winners)==1:
        i = winners[0]
        radius = min(dist(templates[i],v) for j,v in templates.items() if j!=i)/2
        issued = dist(x,templates[i])<radius
    return dict(calls=1,empty=int(not templates),one=int(len(templates)==1),
                competitive=int(len(templates)>=2),forced_right=hit,forced_wrong=int(bool(winners))-hit,
                forced_cross=cross,ties=int(len(winners)>1),right=issued*hit,wrong=issued*(1-hit),
                cross=issued*cross,abstain=int(not issued))


groups = defaultdict(Counter)
names = defaultdict(set)
dates = defaultdict(set)
details = defaultdict(Counter)
for label,source,copies,first in [('S01',left,lc,lf),('S24G',right,rc,rf)]:
    batches = defaultdict(list)
    for key,items in source.items():
        d,n,t,*g = key
        for v in items:
            if eligible(key,v,copies):
                w,k,u,x = v
                batches[d].append((u,w,tuple(i/sum(g[:4]) for i in g[:4])))
    assert sum(map(len,batches.values()))=={'S01':488,'S24G':250}[label]
    history = defaultdict(lambda:defaultdict(list))
    units = defaultdict(set)
    first_unit = {}
    for d,batch in sorted(batches.items()):
        era = 'late' if d.year>2010 else 'early'
        profiles = {scope:{i:center(v) for i,v in ref.items()} for scope,ref in history.items()}
        additions = defaultdict(list)
        for u,w,x in batch:
            local = profiles.get(u,{})
            global_all = profiles.get('*',{})
            common = len(local)>=2 and len(global_all)>=2
            for method,roster in [('local',local),('global',global_all)]:
                status = 'known' if w in roster else 'missing'
                metrics = decide(x,roster,w,u,units)
                key = (label,d,u,w,method,status,len(roster),int(d==first[w]),
                       int(not local),int(first_unit.get(u,d).year>2010))
                details[key].update(metrics)
                cuts = [('all','all'),('unit',u),('name',w),('day',d),
                        ('prior_unit','yes' if local else 'no'),
                        ('raw','first' if d==first[w] else 'later'),
                        ('size',str(min(2,len(roster)))),('common',int(common)),
                        ('unit_origin','new' if first_unit.get(u,d).year>2010
                         else 'early')]
                for period in ['full',era]:
                    for cut,value in cuts:
                        for state in ['all',status]:
                            key = (label,period,method,state,cut,value)
                            groups[key].update(metrics)
                            names[key].add(w)
                            dates[key].add(d)
            for scope in (u,'*'):
                additions[scope,w].append(x)
        for (scope,w),v in additions.items():
            history[scope][w].append(center(v))
            if scope!='*':
                units[w].add(scope)
                first_unit.setdefault(scope,d)
write('days',[dict(source=l,day=d,unit=u,name=w,method=m,status=s,size=n,raw_first=f,
                   unit_first=a,unit_after2010=b,**v) for (l,d,u,w,m,s,n,f,a,b),v in sorted(details.items())])
out = []
for key,v in sorted(groups.items()):
    l,p,m,s,c,k = key
    assert v['right']+v['wrong']+v['abstain']==v['calls']
    assert v['forced_right']+v['forced_wrong']+v['empty']==v['calls']
    out.append(dict(source=l,era=p,method=m,status=s,cut=c,value=k,ids=len(names[key]),
                    dates=len(dates[key]),**v))
write('summary',out)
