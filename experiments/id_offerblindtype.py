"""Type routing on S01, using the gallery and decision rules from offerstable 235d13d77."""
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
    with (here/f'id-offerblindtype-{label}.csv').open('w',newline='') as f:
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
def refit(ref,omit=None):
    return {i:center(remaining) for i,days in ref.items()
            if (remaining:=[v for d,v in days.items() if d!=omit])}


def decide(x,templates):
    if len(templates)<2:
        return '','','small','',''
    ranked = sorted((dist(x,v)**2,i) for i,v in templates.items())
    best,i = ranked[0]
    radius = min(dist(templates[i],v) for h,v in templates.items() if h!=i)/2
    reason = 'tie' if ranked[1][0]-best<=1e-12 else 'radius' if best**.5>=radius else 'issued'
    return i if reason=='issued' else '',i,reason,best**.5,radius


def route(x,profiles,counts):
    if not profiles:
        return {'centroid':'','plurality':''}
    costs = {t:dist(x,v)**2 for t,v in profiles.items()}
    closest = [t for t,v in costs.items() if v-min(costs.values())<=1e-12]
    popular = [t for t,v in counts.items() if v==max(counts.values())]
    return {'centroid':closest[0] if len(closest)==1 else '',
            'plurality':popular[0] if len(popular)==1 else ''}


def offer(x,ref):
    full = refit(ref)
    winner,_,reason,_,_ = decide(x,full)
    two = bool(winner and len(ref[winner])>=2)
    support = stable = two
    if winner:
        for omit in sorted({s for dates in ref.values() for s in dates}):
            gallery = refit(ref,omit)
            again = decide(x,gallery)[0]
            support &= len(gallery)>=2
            stable &= again==winner
    assert not stable or support
    return dict(winner=winner,reason=reason,size=len(full),original=int(bool(winner)),
                two=int(two),support=int(support),stable=int(stable))


batches = defaultdict(list)
for row,(d,n,t,u,w,length,g) in enumerate(rows,2):
    if g and min(g)>0 and length>0 and copies[d,g]==1 and len(u)==1 and u.isalpha():
        batches[d].append((row,u,n,t,w,tuple(i/sum(g) for i in g)))
counts = defaultdict(Counter)
type_days = defaultdict(lambda:defaultdict(dict))
history = defaultdict(lambda:defaultdict(dict))
results = []
for d,batch in sorted(batches.items()):
    profiles = {key:refit(type_days[key]) for key in {(u,n) for _,u,n,*_ in batch}}
    type_add = defaultdict(list)
    name_add = defaultdict(list)
    for row,u,n,t,w,x in batch:
        options = profiles[u,n]
        choices = route(x,options,counts[u,n])
        if not t or 'NOISE' in t:
            continue
        type_add[u,n,t].append(x)
        if not known(w):
            continue
        name_add[u,n,t,w].append(x)
        status = 'first_cell' if not options else 'seen' if t in options else 'new_type'
        for method,k in dict(supplied=t,**choices).items():
            ref = history[u,n,k]
            decision = offer(x,ref)
            if method=='supplied':
                manual = decision
            r = dict(row=row,day=d,unit=u,n=n,name=w,kind=t,status=status,
                     type_options=len(options),method=method,route=k,correct=int(k==t),
                     missing=int(not k),manual_open=int(w not in history[u,n,t]),
                     route_open=int(bool(k) and w not in ref),**decision)
            for gate in ('original','support','stable'):
                pred = decision['winner'] if decision[gate] else ''
                truth_route = manual['winner'] if manual[gate] else ''
                r.update({gate+'_'+key:int(val) for key,val in dict(
                    hits=pred==w,wrong=bool(pred) and pred!=w,refused=not pred,
                    manual_open_wrong=bool(pred) and pred!=w and r['manual_open'],
                    route_open_wrong=bool(pred) and r['route_open'],
                    lost_hit=truth_route==w and pred!=w,gained_hit=truth_route!=w and pred==w,
                    withdrawn=bool(truth_route) and not pred,added=bool(pred) and not truth_route,
                    switched=bool(pred and truth_route) and pred!=truth_route).items()})
            results.append(r)
    for (u,n,t),v in type_add.items():
        counts[u,n][t]+=len(v)
        type_days[u,n][t][d]=center(v)
    for (u,n,t,w),v in name_add.items():
        history[u,n,t][w][d]=center(v)
assert len(results)==3*2676
write('queries',results)
groups = defaultdict(list)
for r in results:
    cuts = [('all','all'),('era','early' if r['day'].year<2014 else 'late'),
            ('routing','missing' if r['missing'] else 'correct' if r['correct'] else 'incorrect')]
    for f in ('day','name','status','kind','unit','manual_open'):
        cuts.append((f,r[f]))
    for scope,value in cuts:
        groups[scope,value,r['method']].append(r)
summary = []
for (scope,value,method),sub in sorted(groups.items()):
    days = defaultdict(list)
    for r in sub:
        days[r['day']].append(r)
    rec = dict(scope=scope,value=value,method=method,calls=len(sub),dates=len(days))
    for f in ('correct','missing','route_open','manual_open','two','support','original','stable'):
        rec[f]=sum(r[f] for r in sub)
        rec[f+'_day']=mean(mean(r[f] for r in v) for v in days.values())
    for key in sub[0]:
        if key.startswith(('original_','support_','stable_')):
            rec[key]=sum(r[key] for r in sub)
    for gate in ('original','support','stable'):
        assert rec[gate]+rec[gate+'_refused']==len(sub)
        assert rec[gate]==rec[gate+'_hits']+rec[gate+'_wrong']
        rec[gate+'_precision']=rec[gate+'_hits']/rec[gate] if rec[gate] else ''
        for f in ('hits','wrong','refused'):
            k = gate+'_'+f
            rec[k+'_day']=mean(mean(r[k] for r in v) for v in days.values())
    summary.append(rec)
write('summary',summary)
for v in summary:
    if v['scope'] in ('all','era','status','routing') or (v['scope']=='name' and v['value']=='5586'):
        print(v['scope'],v['value'],v['method'],v['calls'],v['dates'],v['correct'],round(v['correct_day'],5),
              v['missing'],v['route_open'],*[v[k+'_'+f] for k in ('original','support','stable')
                                         for f in ('hits','wrong','refused','lost_hit','gained_hit')])
# Post hoc concentration and route competition checks.
daily = {(r['value'],r['method']):r for r in summary if r['scope']=='day'}
differences = []
for d in sorted(batches):
    if (d,'centroid') in daily:
        a,b = daily[d,'centroid'],daily[d,'plurality']
        differences.append((a['correct']-b['correct'],a['calls']))
print('dates better tied worse',sum(v>0 for v,n in differences),sum(v==0 for v,n in differences),
      sum(v<0 for v,n in differences))
for equal in (True,False):
    gains = []
    for j in range(len(differences)):
        others = differences[:j]+differences[j+1:]
        gains.append(mean(v/n for v,n in others) if equal else sum(v for v,n in others)/sum(n for v,n in others))
    print('omit one date equal',equal,min(gains),max(gains))
for method in ('centroid','plurality'):
    block = [r for r in results if r['method']==method and r['type_options']>=2]
    print('multiple earlier types',method,len(block),sum(r['correct'] for r in block))
