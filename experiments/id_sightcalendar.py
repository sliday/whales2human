"""Compare equally short candidate rosters from earlier dates."""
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
    with (here/f'id-sightcalendar-{label}.csv').open('w',newline='') as f:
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
import openpyxl

path = root/'independentset/photo.xlsx'
assert sha256(path.read_bytes()).hexdigest()=='10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f'
book = openpyxl.load_workbook(path,read_only=True,data_only=True)
sheet = iter(book['Pix'].values)
header = next(sheet)
photos = defaultdict(set)
for v in sheet:
    r = dict(zip(header,v))
    if str(r['IDN']).isdigit() and int(r['IDN']) and r['Class']!='M':
        photos[date(r['Year'],r['Month'],r['Day'])].add(str(int(r['IDN'])))
book.close()


def center(v):
    return tuple(map(mean,zip(*v)))


def known(w):
    return len(w)==4 and w.isdigit() and int(w)>0


def score(costs,roster,templates,w):
    retained = int(w in roster)
    choices = []
    if roster:
        best = min(costs[i] for i in roster)
        choices = [i for i in roster if costs[i]-best<=1e-12]
    hit = int(w in choices)/len(choices) if choices else 0
    out = dict(retained=retained,forced=int(bool(roster)),forced_hit=hit,forced_wrong=int(bool(roster))-hit)
    issue = False
    if len(choices)==1 and len(roster)>=2:
        i = choices[0]
        radius = min(dist(templates[i],templates[z]) for z in templates if z!=i)/2
        issue = costs[i]**.5<radius
    out.update(fixed_hit=issue*hit,fixed_wrong=issue*(1-hit),refuse=int(not issue))
    return out

batches = defaultdict(lambda:defaultdict(list))
for d,n,t,u,w,length,g in rows:
    if (g and min(g)>0 and length>0 and copies[d,g]==1 and len(u)==1 and u.isalpha()
            and known(w) and t and 'NOISE' not in t):
        batches[d][u,t,n].append((w,tuple(i/sum(g) for i in g)))
history = defaultdict(lambda:defaultdict(list))
groups = defaultdict(lambda:defaultdict(Counter))
membership = defaultdict(set)


def top(values,k):
    if not k:
        return [frozenset()]
    boundary = sorted(values.values(),reverse=True)[k-1]
    core = {i for i,v in values.items() if v>boundary}
    tied = sorted(i for i,v in values.items() if v==boundary)
    return [frozenset(core.union(extra)) for extra in combinations(tied,k-len(core))]


last,anytype = {},{}
lists = []
detail = defaultdict(Counter)
for d,batch in sorted(batches.items()):
    frequency = Counter(i for stamp,group in photos.items() if stamp<d for i in group)
    chosen = {}
    for u in sorted({key[0] for key in batch}):
        members = {w for w in membership if membership[w]=={u}}
        chosen[u] = max((s for s,p in photos.items() if s<d and members&p),default=None)
    for (u,t,n),calls in batch.items():
        ref = history[u,t,n]
        templates = {i:center(v) for i,v in ref.items()}
        stamp = chosen[u]
        prior = frozenset(templates.keys()&photos[stamp]) if stamp else frozenset()
        k = len(prior)
        rankings = dict(frequency={i:frequency[i] for i in ref},
                        recent={i:last[u,t,n,i] for i in ref},
                        anytype={i:anytype[u,i] for i in ref})
        options = dict(prior=[prior],**{m:top(v,k) for m,v in rankings.items()})
        agreement = {m:mean(int(v==prior) for v in group) for m,group in options.items()}
        def names(v):
            return '_'.join(sorted(v))
        for method,group in options.items():
            assert all(len(v)==k and v<=templates.keys() for v in group)
            lists.append(dict(day=d,unit=u,kind=t,n=n,calls=len(calls),roster=names(ref),
                              photo_date=stamp,prior=names(prior),method=method,
                              choices='|'.join(names(v) for v in group),prob_same=agreement[method],
                              ranking=' '.join(f'{i}={v}' for i,v in sorted(rankings.get(method,{}).items()))))
        for w,x in calls:
            costs = {i:dist(x,v)**2 for i,v in templates.items()}
            state = 'known' if w in templates else 'open'
            cuts = [('all','all'),('day',d),('unit',u),('era','early' if d.year<=2010 else 'late'),
                    ('size',min(2,k)),('strict',int(0<k<len(ref))),('strict_multi',int(2<=k<len(ref)))]
            for m,p in agreement.items():
                if m!='prior':
                    cuts.append(('match_'+m,'same' if p==1 else 'possible' if p else 'different'))
            for method,group in options.items():
                draws = [score(costs,roster,templates,w) for roster in group]
                obs = {f:mean(v[f] for v in draws) for f in draws[0]}
                obs.update(calls=1,lost=int(w in templates)-obs['retained'],same=agreement[method],
                           disjoint=mean(int(k>0 and not v&prior) for v in group),tie=int(len(group)>1))
                detail[d,u,t,n,w,state,method,len(templates),k].update(obs)
                for panel in [state,'all']:
                    for cut,value in cuts:
                        groups[panel,cut,value,method][d].update(obs)
    for (u,t,n),calls in batch.items():
        add = defaultdict(list)
        for w,x in calls:
            membership[w].add(u)
            add[w].append(x)
            anytype[u,w] = last[u,t,n,w] = d
        for w,v in add.items():
            history[u,t,n][w].append(center(v))
out = []
for (panel,cut,value,method),byday in sorted(groups.items()):
    r = dict(panel=panel,cut=cut,value=value,method=method,dates=len(byday))
    for f in next(iter(byday.values())):
        r[f] = sum(v[f] for v in byday.values())
        r[f+'_day'] = mean(v[f]/v['calls'] for v in byday.values())
    if panel==cut=='all':
        assert r['calls']==2676 and len(byday)==56 and r['forced']==2147
        if method=='prior':
            assert (r['forced_hit'],r['fixed_hit'],r['fixed_wrong'])==(856,87,67)
    out.append(r)
omissions = []
for method in options:
    dates = groups['all','all','all',method]
    for omit in sorted(dates):
        sub = [v for day,v in dates.items() if day!=omit]
        omissions.append(dict(method=method,omit=omit,hits=sum(v['forced_hit'] for v in sub),
                              hit_rate=mean(v['forced_hit']/v['calls'] for v in sub)))
write('summary',out)
write('omissions',omissions)
write('lists',lists)
write('cells',[dict(day=d,unit=u,kind=t,n=n,name=w,state=state,method=m,full=size,filtered=k,**obs)
               for (d,u,t,n,w,state,m,size,k),obs in sorted(detail.items())])
