"""Cross-era offer comparison and lag veto without photos."""
import csv
from collections import Counter, defaultdict
from datetime import datetime, date, timedelta
from hashlib import sha256
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
s = root/'S01/DominicaCodas.csv'
assert sha256(s.read_bytes()).hexdigest()=='53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'
def write(label,records):
    with (here/f'id-offerage-{label}.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=records[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)

from itertools import combinations
rows = []
copies = Counter()
with s.open(encoding='utf-8-sig') as file:
    for r in csv.DictReader(file):
        d = datetime.strptime(r['Date'].replace('-','/'),'%d/%m/%Y').date()
        n = int(r['nClicks'])
        g = tuple(round(float(r[f'ICI{i}'] or 0),4) for i in range(1,n)) if 3<=n<=10 else ()
        copies[d,g]+=1
        rows.append((d,n,r['CodaType'].upper(),r['Unit'],r['IDN'],round(float(r['Duration']),4),g))
from math import dist
from statistics import mean
def center(v):
    return tuple(map(mean,zip(*v)))


def known(w):
    return len(w)==4 and w.isdigit() and int(w)>0
batches = defaultdict(lambda:defaultdict(list))
for d,n,t,u,w,length,g in rows:
    if (g and min(g)>0 and length>0 and copies[d,g]==1 and len(u)==1 and u.isalpha()
            and known(w) and t and 'NOISE' not in t):
        batches[d][u,t,n].append((w,tuple(i/sum(g) for i in g)))
history = defaultdict(lambda:defaultdict(list))
first = {}
for d,n,t,u,w,length,g in rows:
    first[w] = min(d,first.get(w,d))
last = {}
latest = {}
offers = []
counts = defaultdict(Counter)
for d,batch in sorted(batches.items()):
    era = 'early' if d.year<2011 else 'late'
    for (u,t,n),calls in batch.items():
        ref = history[u,t,n]
        templates = {i:center(v) for i,v in ref.items()}
        for w,x in calls:
            status = 'known' if w in ref else 'other_cell' if w in latest else 'new'
            candidate,lag,band = '',None,''
            if len(ref)>=2:
                ranked = sorted((dist(x,v)**2,i) for i,v in templates.items())
                best,i = ranked[0]
                radius = min(dist(templates[i],v) for h,v in templates.items() if h!=i)/2
                if ranked[1][0]-best>1e-12 and best**.5<radius:
                    candidate = i
                    lag = (d-last[u,t,n,i]).days
                    band = '1-30' if lag<=30 else '31-365' if lag<=365 else '366+'
                    any_lag = (d-latest[i]).days
                    assert 0<any_lag<=lag
                    offers.append(dict(era=era,day=d,unit=u,kind=t,n=n,size=len(ref),name=w,
                                       status=status,raw_first=int(d==first[w]),suggested=i,
                                       last=last[u,t,n,i],lag=lag,band=band,any_lag=any_lag,
                                       right=int(w==i),keep=int(lag<=365)))
            issue = bool(candidate)
            hit = candidate==w
            keep = issue and lag<=365
            groups = [('all','all'),('unit',u),('day',d),('name',w),('status',status),
                      ('type',t),('raw_first',int(first[w]==d))]
            if issue:
                groups.extend([('winner',candidate),('lag',band)])
            if status!='known':
                groups.append(('status','open'))
            for key in groups:
                counts[era,*key].update(calls=1,offers=int(issue),hits=int(hit),wrong=int(issue and not hit),
                    known_wrong=int(issue and not hit and status=='known'),open_wrong=int(issue and status!='known'),
                    kept=int(keep),kept_hits=int(keep and hit),kept_wrong=int(keep and not hit),
                    lost=int(hit and not keep),prevented=int(issue and not hit and not keep))
    for (u,t,n),calls in batch.items():
        byname = defaultdict(list)
        for w,x in calls:
            byname[w].append(x)
            last[u,t,n,w]=latest[w]=d
        for w,v in byname.items():
            history[u,t,n][w].append(center(v))


def fraction(x,y):
    return x/y if y else ''


assert [(counts[e,'all','all']['hits'],counts[e,'all','all']['wrong']) for e in ('early','late')]==[(141,91),(23,156)]
write('offers',offers)
write('summary',[dict(era=e,scope=s,value=k,**v,precision=fraction(v['hits'],v['offers']),
                      kept_precision=fraction(v['kept_hits'],v['kept']))
                 for (e,s,k),v in sorted(counts.items())])
base = ['unit','kind','n']
levels = dict(pooled=[],cell=base,size=base+['size'],band=base+['size','band'],exact=base+['size','lag'])
output,details = [],[]
for panel in ['all','known','open']:
    sub = [v for v in offers if panel=='all' or (v['status']=='known')==(panel=='known')]
    for omit in ['']+sorted({v['day'] for v in sub}):
        for level,fields in levels.items():
            tables = {e:defaultdict(list) for e in ['early','late']}
            for r in sub:
                if r['day']!=omit:
                    tables[r['era']][tuple(r[f] for f in fields)].append(r)
            shared = sorted(tables['early'].keys()&tables['late'].keys())
            weights = {k:min(len(tbl[k]) for tbl in tables.values()) for k in shared}
            mass = sum(weights.values())
            row = dict(panel=panel,omit=omit,level=level,shared=len(shared),mass=mass)
            for e,tbl in tables.items():
                retained = [v for k in shared for v in tbl[k]]
                row[e+'_offers']=len(retained)
                row[e+'_dates']=len({v['day'] for v in retained})
                row[e+'_ids']=len({v['name'] for v in retained})
                row[e+'_precision']=fraction(sum(weights[k]*mean(v['right'] for v in tbl[k]) for k in shared),mass)
                row[e+'_open']=fraction(sum(weights[k]*mean(v['status']!='known' for v in tbl[k]) for k in shared),mass)
                if not omit:
                    for k in shared:
                        details.append(dict(panel=panel,level=level,cell=' '.join(map(str,k)),era=e,
                                            weight=weights[k],offers=len(tbl[k]),hits=sum(v['right'] for v in tbl[k]),
                                            dates=' '.join(map(str,sorted({v['day'] for v in tbl[k]})))))
            row['delta']=row['late_precision']-row['early_precision'] if mass else ''
            output.append(row)
write('standard',output)
write('cells',details)
omissions = []
for era in ['early','late']:
    for omit in sorted(k for e,s,k in counts if e==era and s=='day'):
        v = counts[era,'all','all'] - counts[era,'day',omit]
        omissions.append(dict(era=era,omit=omit,calls=v['calls'],offers=v['offers'],kept=v['kept'],
            lost=v['lost'],prevented=v['prevented'],precision=fraction(v['hits'],v['offers']),
            kept_precision=fraction(v['kept_hits'],v['kept'])))
write('omissions',omissions)
