"""Rolling historical J cross-date transfer."""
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
    with (here/f'id-pairearly-{label}.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=records[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)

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


def center(x):
    return tuple(map(mean,zip(*x)))


def radius(templates,w):
    gap,rival = min((dist(templates[w],x),i) for i,x in templates.items() if i!=w)
    return gap/2,rival


data = defaultdict(lambda:defaultdict(list))
for d,n,t,u,w,length,g in rows:
    if (u,t,n)==('J','1+1+3',5) and len(w)==4 and w.isdigit() and int(w)>0:
        if 2005<=d.year<=2010 and length>0 and min(g)>0 and copies[d,g]==1:
            data[w][d].append((tuple(i/sum(g) for i in g),(length,)))
from itertools import combinations
assert sum(len(v) for days in data.values() for v in days.values())==282


def evaluate(r,x,w,roster,active):
    if not roster:
        return
    costs = {i:dist(x,v)**2 for i,v in roster.items()}
    choices = [i for i,v in costs.items() if v-min(costs.values())<=1e-12]
    share = 1/len(choices)
    r['hits'] += share*(w in choices)
    if active:
        r['expected'] += share*len(set(choices)&active)/len(active)
    if len(choices)==1 and len(roster)>=2:
        i = choices[0]
        if dist(x,roster[i])<radius(roster,i)[0]:
            r['correct' if i==w else 'wrong'] += 1


records = []
for j,method in enumerate(['shape','duration']):
    for d in sorted({d for days in data.values() for d in days}):
        target = {w for w in data if d in data[w]}
        galleries = {}
        for mode,limit in [('year',365),('past',9999)]:
            roster = {}
            for w,days in data.items():
                ref = [center([v[j] for v in group]) for t,group in days.items() if 0<(d-t).days<=limit]
                if ref:
                    roster[w]=center(ref)
            galleries[mode] = roster
        galleries['restricted'] = {w:galleries['past'][w] for w in galleries['year']}
        for mode,roster in galleries.items():
            active = target & roster.keys()
            views = [('',roster,target)]
            if mode!='restricted':
                for a,b in combinations(sorted(active),2):
                    views.append((a+'_'+b,{i:roster[i] for i in [a,b]},{a,b}))
            for pair,ref,queries in views:
                for w in sorted(queries):
                    values = data[w][d]
                    r = dict(method=method,mode=mode,day=d,name=w,pair=pair,roster='_'.join(sorted(ref)),
                             size=len(ref),active=len(active) if not pair else 2,known=int(w in ref),
                             common=int(w in galleries['year'] and len(galleries['year'])>=2),
                             calls=len(values),hits=0,expected=0,correct=0,wrong=0,
                             chance=1/len(ref) if w in ref else 0)
                    for v in values:
                        evaluate(r,v[j],w,ref,active if not pair else queries)
                    r['withheld'] = r['calls']-r['correct']-r['wrong']
                    records.append(r)
write('days',records)
out = []


def report(rows,panel,omit=''):
    r = dict(method=method,mode=mode,panel=panel,omit=omit,calls=sum(x['calls'] for x in rows),
             ids=len({x['name'] for x in rows}),days=len({x['day'] for x in rows}),blocks=len(rows))
    for f in ('hits','expected','chance','correct','wrong','withheld'):
        r[f] = sum(x[f] for x in rows) if f!='chance' else ''
        for key in ('day','name'):
            buckets = defaultdict(list)
            for x in rows:
                buckets[x[key]].append(x[f] if f=='chance' else x[f]/x['calls'])
            r[f+'_'+key] = mean(mean(v) for v in buckets.values()) if rows else ''
    out.append(r)


for method in ['shape','duration']:
    for mode in ['year','restricted','past']:
        rows = [x for x in records if x['method']==method and x['mode']==mode]
        main = [x for x in rows if not x['pair']]
        known = [x for x in main if x['known'] and x['size']>=2]
        report([x for x in main if not x['known']],'missing')
        report([x for x in main if x['known'] and x['size']==1],'one')
        report(known,'known')
        report([x for x in known if x['common']],'common')
        report([x for x in known if x['active']>=2],'shared')
        for d in sorted({x['day'] for x in known}):
            report([x for x in known if x['day']!=d],'omit',d)
        for pair in sorted({x['pair'] for x in rows if x['pair']}):
            report([x for x in rows if x['pair']==pair],pair)
write('summary',out)

# Post hoc enumeration with forecasts held fixed.
from itertools import permutations, product
blocks = defaultdict(dict)
for r in records:
    if r['mode']=='year' and not r['pair'] and r['active']>=2 and r['known']:
        blocks[r['day']][r['name']]=r['roster'].split('_')
scores = {}
for d,queries in blocks.items():
    for perm in permutations(sorted(queries)):
        for j in (0,1):
            means = []
            for w,label in zip(sorted(queries),perm):
                ref = {i:center([center([v[j] for v in group]) for t,group in data[i].items()
                                 if 0<(d-t).days<=365]) for i in queries[w]}
                c = Counter()
                for v in data[w][d]:
                    evaluate(c,v[j],label,ref,set(queries))
                means.append(c['hits']/len(data[w][d]))
            scores[d,perm,j]=mean(means)
null = []
for labels in product(*(permutations(sorted(q)) for q in blocks.values())):
    a,b = [mean(scores[d,p,j] for d,p in zip(blocks,labels)) for j in (0,1)]
    null.append(dict(assigned=' '.join('_'.join(p) for p in labels),shape=a,duration=b,gap=a-b))
assert len(null)==36
for m in ['shape','duration']:
    r = next(r for r in out if r['method']==m and r['mode']=='year' and r['panel']=='shared')
    assert abs(null[0][m]-r['hits_day'])<1e-12
    assert abs(mean(v[m] for v in null)-r['expected_day'])<1e-12
for row in null:
    for m in ['shape','gap']:
        row[m+'_tail']=int(row[m]>=null[0][m]-1e-12)
write('null',null)
