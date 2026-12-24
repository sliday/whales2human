"""First raw ID-day social unit predictions using the S01 offerstable parser."""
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
    with (here/f'id-unitfirst-{label}.csv').open('w',newline='') as f:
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
def best(scores):
    low = min(scores.values(),default=0)
    winners = [k for k,v in scores.items() if v-low<=1e-12]
    return winners[0] if len(winners)==1 else ''


def models(ref,field):
    daily = defaultdict(lambda:defaultdict(list))
    for d,u,w,t,x,z in ref:
        k = {'unit':u,'duration':u,'type':t,'individual':(u,w)}[field]
        daily[k][d].append(z if field=='duration' else x)
    return {k:center([center(v) for v in m.values()]) for k,m in daily.items()}


def winner(x,model,individual=False):
    distances = defaultdict(lambda:float('inf'))
    for k,v in model.items():
        u = k[0] if individual else k
        distances[u] = min(distances[u],dist(x,v)**2)
    return best(distances)


def predict(x,z,history):
    ref = history[len(x)+1]
    units = {u for d,u,*_ in ref}
    choices = dict.fromkeys(('shape','duration','calls','dates','individual','repertoire',
                             'within_unit','within_individual'),'')
    if len(units)<2:
        return units,'',set(),choices
    counts = Counter(u for d,u,*_ in ref)
    bydate = defaultdict(Counter)
    for d,u,w,t,*_ in ref:
        bydate[u,d][t]+=1
    dates = Counter(u for u,d in bydate)
    choices.update(shape=winner(x,models(ref,'unit')),duration=winner(z,models(ref,'duration')),
                   calls=best({u:-v for u,v in counts.items()}),dates=best({u:-v for u,v in dates.items()}),
                   individual=winner(x,models(ref,'individual'),True))
    route = winner(x,models(ref,'type'))
    sub = [v for v in ref if v[3]==route]
    represented = {u for d,u,*_ in sub}
    if len(represented)>=2:
        shares = {u:mean(v[route]/v.total() for (unit,d),v in bydate.items() if u==unit)
                  for u in represented}
        choices.update(repertoire=best({u:-v for u,v in shares.items()}),
                       within_unit=winner(x,models(sub,'unit')),
                       within_individual=winner(x,models(sub,'individual'),True))
    return units,route,represented,choices


first = {}
raw_units = defaultdict(set)
for d,n,t,u,w,z,g in rows:
    if known(w) and w!='9999':
        first[w] = min(d,first.get(w,d))
        if len(u)==1 and u.isalpha():
            raw_units[d].add(u)
batches = defaultdict(list)
fresh = defaultdict(set)
for j,(d,n,t,u,w,z,g) in enumerate(rows,2):
    if w in first and len(u)==1 and u.isalpha() and g and min(g)>0 and z>0 and copies[d,g]==1:
        batches[d].append((j,u,w,t,tuple(i/sum(g) for i in g),(z,)))
        if first[w]==d:
            fresh[d].add(u)
history = defaultdict(list)
out = []
for day,batch in sorted(batches.items()):
    for j,u,w,t,x,z in batch:
        if first[w]!=day:
            continue
        units,route,represented,choices = predict(x,z,history)
        status = 'absent' if u not in units else 'alone' if len(units)<2 else 'supported'
        out.append(dict(row=j,day=day,name=w,unit=u,n=len(x)+1,kind=t,clean=int(bool(t and 'NOISE' not in t)),
                        mixed=int(len(raw_units[day])>=2),mixed_first=int(len(fresh[day])>=2),
                        units=' '.join(sorted(units)),size=len(units),status=status,
                        route=route,route_size=len(represented),
                        routed=int(len(represented)>=2 and u in represented),**choices))
    for j,u,w,t,x,z in batch:
        if t and 'NOISE' not in t:
            history[len(x)+1].append((day,u,w,t,x,z))
write('queries',out)
write('first',[dict(name=w,first=d,raw=sum(r[4]==w and r[0]==d for r in rows),
                    eligible=sum(r['name']==w for r in out),
                    competitive=sum(r['name']==w and r['size']>=2 for r in out),
                    supported=sum(r['name']==w and r['status']=='supported' for r in out))
               for w,d in sorted(first.items())])
groups = defaultdict(list)
for r in out:
    cuts = [('all','all'),('status',r['status']),('mixed',r['mixed']),('mixed_first',r['mixed_first']),
            ('clean',r['clean']),('size',min(2,r['size'])),('day',r['day']),('name',r['name']),('unit',r['unit'])]
    if r['size']>=2:
        cuts.append(('competitive',r['status']))
    if r['status']=='supported':
        cuts.extend([('supported_'+f,r[f]) for f in ('day','name','mixed','mixed_first','clean','routed','unit')])
        cuts.append(('supported_era','late' if r['day'].year>=2014 else 'early'))
    for key in cuts:
        groups[key].append(r)
panel = groups['status','supported']
for omit in sorted({v['day'] for v in panel}):
    groups['omit_day',omit] = [v for v in panel if v['day']!=omit]
stats = []
for (scope,value),sub in sorted(groups.items()):
    for method in [*choices,'uniform']:
        ids,dates = defaultdict(list),defaultdict(list)
        issued = 0
        for r in sub:
            if method=='uniform':
                active = r['size']>=2
                hit = int(r['status']=='supported')/r['size'] if active else 0
            else:
                active = bool(r[method])
                hit = int(r[method]==r['unit'])
            issued+=active
            ids[r['name']].append(hit)
            dates[r['day']].append(hit)
        hits = sum(map(sum,ids.values()))
        stats.append(dict(scope=scope,value=value,method=method,calls=len(sub),ids=len(ids),days=len(dates),
                          hits=hits,wrong=issued-hits,withheld=len(sub)-issued,
                          macro_id=mean(map(mean,ids.values())),macro_day=mean(map(mean,dates.values()))))
write('summary',stats)
for v in stats:
    if v['scope'] in ('all','status','supported_routed','supported_clean','supported_era') and (
        v['method']=='shape' or v['scope']=='all' or (v['scope']=='status' and v['value']=='supported')
        or (v['scope']=='supported_routed' and v['value']==1)):
        print(*v.values())
for key in ('macro_day','macro_id'):
    for method in ('duration','calls','dates','uniform'):
        omissions = {(v['value'],v['method']):v[key] for v in stats if v['scope']=='omit_day'}
        diffs = [val-omissions[d,method] for (d,a),val in omissions.items() if a=='shape']
        print('shape minus',method,key,min(diffs),max(diffs))
# Post hoc ambiguity check. Earlier pooled labels never enter named training.
possible = Counter((w,d) for d,n,t,u,label,z,g in rows if '/' in label
                   for w in label.split('/') if w in first and d<first[w])
print('possible earlier pooled mentions',sorted(possible.items()))
exclude = {name for name,d in possible}
for method in ('shape','duration'):
    reduced = defaultdict(list)
    for r in panel:
        if r['name'] not in exclude:
            reduced[r['name']].append(r[method]==r['unit'])
    print('without earlier pooled mentions',method,len(reduced),mean(map(mean,reduced.values())))
