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
    with (here/f'id-unitbag-{label}.csv').open('w',newline='') as f:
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
from bisect import bisect_left
from math import ceil,comb
from random import Random

rng = Random(3059)
with Path(sys.argv[2]).open() as f:
    baseline = {int(r['row']):r for r in csv.DictReader(f)}
assert len(baseline)==859


def mode(labels):
    return best({k:-v for k,v in Counter(labels).items() if k})


def histogram(bundle,field,size):
    freq = Counter(v[field] for v in bundle)
    return tuple(freq[i]/len(bundle) for i in range(size))


def predict(bundle,profiles,frequency):
    estimates = {f:winner(histogram(bundle,f,m),profiles[f]) if len(profiles[f])>=2 else ''
                 for f,m in sizes.items()}
    for f in ('shape_vote','duration_vote'):
        estimates[f] = mode(v[f] for v in bundle)
    estimates['frequency'] = frequency
    return estimates


sizes = dict(count=8,duration=4,joint=32)
history = defaultdict(list)
prior = []
out = []
for day,batch in sorted(batches.items()):
    arrivals = defaultdict(list)
    for j,u,w,t,x,z in batch:
        if first[w]==day:
            arrivals[w].append((len(x)+1,z[0],x,j,u))
    if arrivals:
        lengths = sorted(z for d,u,n,z in prior)
        cuts = [lengths[ceil(len(lengths)*p)-1] for p in (.25,.5,.75)] if lengths else []
        def feature(n,z):
            b = bisect_left(cuts,z)
            return dict(count=n-3,duration=b,joint=4*(n-3)+b)
        past = defaultdict(lambda:defaultdict(list))
        for d,u,n,z in prior:
            past[u][d].append(feature(n,z))
        profiles = {f:{u:center([histogram(v,f,m) for v in dates.values()])
                       for u,dates in past.items()} for f,m in sizes.items()}
        frequency = best({u:-len(v) for u,v in past.items()}) if len(past)>=2 else ''
        shape = {n:models(v,'unit') for n,v in history.items()}
        durations = {n:models(v,'duration') for n,v in history.items()}
    for w,calls in sorted(arrivals.items()):
        unit, = {u for n,z,x,j,u in calls}
        items = []
        for n,z,x,j,u in sorted(calls):
            v = feature(n,z)
            v['shape_vote'] = winner(x,shape[n]) if len(shape.get(n,{}))>=2 else ''
            v['duration_vote'] = winner((z,),durations[n]) if len(durations.get(n,{}))>=2 else ''
            assert (v['shape_vote'],v['duration_vote'])==(baseline[j]['shape'],baseline[j]['duration'])
            items.append(v)
        status = 'absent' if unit not in past else 'alone' if len(past)<2 else 'supported'
        count = len(items)
        samples = dict(full=[items],one=[[v] for v in items])
        if count>=3:
            samples['three'] = (combinations(items,3) if comb(count,3)<=4096 else
                                (rng.sample(items,3) for _ in range(4096)))
        for size,draws in samples.items():
            forecasts = defaultdict(Counter)
            for bundle in draws:
                for method,prediction in predict(bundle,profiles,frequency).items():
                    forecasts[method][prediction]+=1
            for method,results in forecasts.items():
                total = results.total()
                out.append(dict(day=day,name=w,unit=unit,status=status,candidates=' '.join(sorted(past)),
                                mixed=int(len(fresh[day])>1),calls=count,size=size,method=method,
                                draws=total,simulated=int(size=='three' and comb(count,3)>4096),
                                predicted=next(iter(results)) if size=='full' else '',
                                hits=results[unit]/total,wrong=(total-results[unit]-results[''])/total,
                                withheld=results['']/total))
    for j,u,w,t,x,z in batch:
        if t and 'NOISE' not in t:
            history[len(x)+1].append((day,u,w,t,x,z))
            prior.append((day,u,len(x)+1,z[0]))
assert sum(r['calls'] for r in out if r['method']=='joint' and r['size']=='full')==859
write('ids',out)
groups = defaultdict(list)
dates = sorted({r['day'] for r in out if r['status']=='supported'})
for r in out:
    cuts = [('all','all'),('status',r['status']),('mixed',r['mixed']),('day',r['day']),
            ('competition',int(len(r['candidates'].split())>=2))]
    if r['calls']>=3:
        cuts.append(('common','all'))
    if r['status']=='supported':
        cuts.extend([('omit_day',d) for d in dates if d!=r['day']])
        cuts.append(('era','late' if r['day'].year>=2014 else 'early'))
        if r['calls']>=3:
            cuts.append(('common','supported'))
    for cut,value in cuts:
        groups[cut,value,r['size'],r['method']].append(r)
summary = []
for (cut,value,size,method),sub in sorted(groups.items()):
    d = defaultdict(list)
    for v in sub:
        d[v['day']].append(v['hits'])
    summary.append(dict(cut=cut,value=value,size=size,method=method,ids=len(sub),days=len(d),
                        hits=sum(v['hits'] for v in sub),wrong=sum(v['wrong'] for v in sub),
                        withheld=sum(v['withheld'] for v in sub),macro_id=mean(v['hits'] for v in sub),
                        macro_day=mean(mean(v) for v in d.values())))
write('summary',summary)
for k in ('macro_id','macro_day'):
    vals = {(r['value'],r['size'],r['method']):r[k] for r in summary if r['cut']=='omit_day'}
    for z,m in [('one','shape_vote'),('full','shape_vote'),('full','frequency')]:
        diffs = [vals[d,'full','joint']-vals[d,z,m] for d in dates]
        print(k,z,m,min(diffs),max(diffs))
