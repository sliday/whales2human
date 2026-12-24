"""Full prior-day deletion stability of S01 timing offers."""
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
    with (here/f'id-offerstable-{label}.csv').open('w',newline='') as f:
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
from math import comb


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


history = defaultdict(lambda:defaultdict(dict))
queries,trace = [],[]
for d,batch in sorted(batches.items()):
    for (u,t,n),calls in batch.items():
        ref = history[u,t,n]
        full = refit(ref)
        deleted = {day:refit(ref,day) for day in sorted({s for dates in ref.values() for s in dates})}
        for w,x in calls:
            i,nearest,reason,distance,radius = decide(x,full)
            query = len(queries)+1
            issues = Counter()
            if i:
                for day,roster in deleted.items():
                    winner,closest,why,delta,r = decide(x,roster)
                    flag = ('gone' if i not in roster else 'no_rival' if len(roster)<2 else
                            'same' if winner==i else 'switch' if winner else why)
                    issues[flag]+=1
                    trace.append(dict(query=query,day=d,original=i,omit=day,size=len(roster),
                                      nearest=closest,distance=delta,radius=r,issued=winner,flag=flag))
            two = bool(i and len(ref[i])>=2)
            support = two and not issues['no_rival']
            stable = bool(i and issues['same']==len(deleted))
            assert not stable or support
            assert not i or bool(issues['gone'])==(not two)
            stage = ('none' if not i else 'winner' if not two else 'rival' if not support else
                     'geometry' if not stable else 'stable')
            outcome = 'hit' if i==w else 'known_wrong' if w in full else 'open_wrong'
            queries.append(dict(query=query,day=d,unit=u,kind=t,n=n,name=w,known=int(w in full),
                size=len(full),winner=i,days=len(ref[i]) if i else 0,distance=distance,radius=radius,
                reason=reason,outcome=outcome if i else '',stage=stage,original=int(bool(i)),two=int(two),
                support=int(support),stable=int(stable),
                **{f:issues[f] for f in ('same','gone','no_rival','switch','tie')},
                outside=issues['radius']))
        additions = defaultdict(list)
        for w,x in calls:
            additions[w].append(x)
        for w,values in additions.items():
            ref[w][d]=center(values)
assert len(queries)==2676 and sum(r['original'] for r in queries)==411
assert sum(r['outcome']=='hit' for r in queries)==164
write('queries',queries)
write('trace',trace)
rules = ['original','two','support','stable']
outcomes = ['hit','known_wrong','open_wrong']
groups = defaultdict(list)
for r in queries:
    stats = [('all','all'),('era','early' if r['day'].year<2011 else 'late'),
             ('name',r['name']),('status','known' if r['known'] else 'open'),('day',r['day']),
             ('loss',r['stage'])]
    if r['winner']:
        stats.append(('winner',r['winner']))
    if r['day']!=date(2015,3,2):
        stats.extend([('all','without_March2'),('without_March2','known' if r['known'] else 'open')])
    for key in stats:
        groups[key].append(r)
for field in ('day','name'):
    for omit in sorted({r[field] for r in queries if r['support']}):
        groups['omit_'+field,omit] = [r for r in queries if r[field]!=omit]
summary,comparisons = [],[]
for (scope,value),sub in sorted(groups.items()):
    for rule in rules:
        kept = [v for v in sub if v[rule]]
        freq = Counter(v['outcome'] for v in kept)
        summary.append(dict(scope=scope,value=value,rule=rule,calls=len(sub),issued=len(kept),
                            coverage=len(kept)/len(sub),precision=freq['hit']/len(kept) if kept else '',
                            **{f:freq[f] for f in outcomes}))
    if scope not in ('all','era','day','omit_day','omit_name'):
        continue
    for source,rule in [('original','two'),('original','support'),('original','stable'),('support','stable')]:
        perday = defaultdict(list)
        for r in sub:
            if r[source]:
                perday[r['day']].append(r)
        distribution = Counter({0:1})
        expected,seen = Counter(),Counter()
        varying = 0
        for rows_day in perday.values():
            k = sum(v[rule] for v in rows_day)
            m = len(rows_day)
            freq = Counter(v['outcome'] for v in rows_day)
            h = freq['hit']
            seen.update(v['outcome'] for v in rows_day if v[rule])
            for f in outcomes:
                expected[f]+=k*freq[f]/m
            possible = range(max(0,k+h-m),min(k,h)+1)
            varying+=len(possible)>1
            nxt = Counter()
            for a,num in distribution.items():
                for j in possible:
                    nxt[a+j]+=num*comb(h,j)*comb(m-h,k-j)
            distribution = nxt
        assert abs(sum(v*k for k,v in distribution.items())/distribution.total()-expected['hit'])<1e-8
        comparisons.append(dict(scope=scope,value=value,source=source,rule=rule,issued=seen.total(),
                                varying_days=varying,**{f:seen[f] for f in outcomes},
                                **{'expected_'+f:expected[f] for f in outcomes},
                                min_hits=min(distribution),max_hits=max(distribution),
                                upper_tail=sum(v for k,v in distribution.items() if k>=seen['hit'])/distribution.total()))
write('summary',summary)
write('comparisons',comparisons)
