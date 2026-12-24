"""Rolling 365-day panel excluding J."""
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
    with (here/f'id-pairreplicate-{label}.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=records[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)

rows = []
copies = Counter()
with s.open(encoding='utf-8-sig') as file:
    for r in csv.DictReader(file):
        d = datetime.strptime(r['Date'].replace('-','/'),'%d/%m/%Y').date()
        if r["Unit"]=="J" or not 2005<=d.year<=2010:
            continue
        n = int(r['nClicks'])
        g = tuple(round(float(r[f'ICI{i}'] or 0),4) for i in range(1,n)) if 3<=n<=10 else ()
        copies[d,g]+=1
        rows.append((d,n,r["CodaType"].upper(),r["Unit"],r['IDN'],round(float(r['Duration']),4),g))
from math import dist
from statistics import mean


def center(x):
    return tuple(map(mean,zip(*x)))


def radius(templates,w):
    gap,rival = min((dist(templates[w],x),i) for i,x in templates.items() if i!=w)
    return gap/2,rival
from itertools import permutations, product
from math import prod
from random import Random

data = defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
for d,n,t,u,w,length,g in rows:
    if (len(u)==1 and u.isalpha() and t and 'NOISE' not in t and len(w)==4 and w.isdigit()
            and int(w)>0 and g and min(g)>0 and length>0 and copies[d,g]==1):
        data[t,n,u][w][d].append((tuple(i/sum(g) for i in g),(length,)))


def predict(x,ref):
    costs = {i:dist(x,v)**2 for i,v in ref.items()}
    choices = [i for i,v in costs.items() if v-min(costs.values())<=1e-12]
    issue = ''
    if len(choices)==1 and len(ref)>=2 and dist(x,ref[choices[0]])<radius(ref,choices[0])[0]:
        issue = choices[0]
    return Counter({i:1/len(choices) for i in choices}),issue


blocks = []
panels = defaultdict(list)
for (kind,n,u),ids in sorted(data.items()):
    assert u!='J'
    for d in sorted({d for dates in ids.values() for d in dates}):
        refs = [{},{}]
        for w,dates in ids.items():
            previous = [v for day,v in dates.items() if 0<(d-day).days<=365]
            if previous:
                for j in range(2):
                    refs[j][w] = center([center([x[j] for x in group]) for group in previous])
        target = {w for w in ids if d in ids[w]}
        shared = sorted(target & refs[0].keys())
        active = []
        for w in sorted(target):
            values = ids[w][d]
            row = dict(kind=kind,n=n,unit=u,day=d,name=w,calls=len(values),
                       size=len(refs[0]),roster='_'.join(sorted(refs[0])),returns=len(shared),
                       status='missing' if w not in shared else 'alone' if len(shared)<2 else 'supported')
            votes = []
            for j,m in enumerate(['shape','duration']):
                counts,gate = Counter(),Counter()
                for x in values:
                    ballot,pred = predict(x[j],refs[j])
                    counts.update(ballot)
                    gate[pred]+=1
                row[m] = counts[w]
                row[m+'_correct'] = gate[w]
                row[m+'_wrong'] = len(values)-gate[w]-gate['']
                row[m+'_abstain'] = gate['']
                votes.append(counts)
            if row['status']=='supported':
                active.append((row,votes))
            blocks.append(row)
        if active:
            distribution = []
            for perm in permutations(shared):
                scores = []
                for j in range(2):
                    hits = [v[j][label] for (r,v),label in zip(active,perm)]
                    scores.extend([mean(h/r['calls'] for h,(r,v) in zip(hits,active)),sum(hits)])
                distribution.append(scores)
            for j,m in enumerate(['shape','duration']):
                expected = [sum(v[j][i] for i in shared)/len(shared) for r,v in active]
                assert abs(mean(v[2*j+1] for v in distribution)-sum(expected))<1e-10
                assert abs(mean(v[2*j] for v in distribution)-mean(
                    e/r['calls'] for e,(r,v) in zip(expected,active)))<1e-10
                assert abs(distribution[0][2*j+1]-sum(r[m] for r,v in active))<1e-10
            panels[kind,n].append((u,d,[r for r,v in active],distribution))
write('blocks',blocks)
support = []
for k,n,u in sorted(data):
    subset = [r for r in blocks if (r['kind'],r['n'],r['unit'])==(k,n,u)]
    row = dict(kind=k,n=n,unit=u,calls=sum(r['calls'] for r in subset))
    for status in ['missing','alone','supported']:
        part = [r for r in subset if r['status']==status]
        row[status] = sum(r['calls'] for r in part)
        row[status+'_dates'] = len({r['day'] for r in part})
        for m in ['shape','duration']:
            for label in ['correct','wrong','abstain']:
                row[status+'_'+m+'_'+label] = sum(r[m+'_'+label] for r in part)
    support.append(row)
write('support',support)

out = []
def report(k,n,scope,value,sub):
    days = Counter(d for u,d,b,v in sub)
    records = [r for u,d,b,v in sub for r in b]
    total = sum(r['calls'] for r in records)
    row = dict(kind=k,n=n,scope=scope,value=value,units=len({u for u,d,b,v in sub}),
               days=len(days),cells=len(sub),ids=len({r['name'] for r in records}),calls=total)
    variants = []
    for u,d,b,distn in sub:
        variants.append([(v[0]/days[d]/len(days),v[1]/total,v[2]/days[d]/len(days),v[3]/total)
                         for v in distn])
    row['space'] = prod(map(len,variants)) if sub else 0
    row['chance_day'] = mean(sum(1/b[0]['size']/days[d] for u,t,b,v in sub if t==d)
                             for d in days) if sub else ''
    row['chance_call'] = sum(r['calls']/r['size'] for r in records)/total if sub else ''
    for i,name in enumerate(['shape_day','shape_call','duration_day','duration_call']):
        row[name] = sum(v[0][i] for v in variants) if sub else ''
        row[name+'_null'] = sum(mean(p[i] for p in v) for v in variants) if sub else ''
    for m in ['shape','duration']:
        for label in ['correct','wrong','abstain']:
            row[m+'_'+label] = sum(r[m+'_'+label] for r in records)
    tails = Counter()
    mc = row['space']>100000
    if sub and scope in ('all','unit'):
        rng = Random(2510)
        draws = ([rng.choice(v) for v in variants] for _ in range(50000)) if mc else product(*variants)
        for draw in draws:
            a,b,c,e = map(sum,zip(*draw))
            for metric,x,y in [('day',a,c),('call',b,e)]:
                obs = row['shape_'+metric]
                tails['shape_'+metric]+=int(x>=obs-1e-12)
                tails['gap_'+metric]+=int(x-y>=obs-row['duration_'+metric]-1e-12)
            tails['draws']+=1
    row['draws'] = tails['draws']
    for key in ['shape_day','gap_day','shape_call','gap_call']:
        row[key+'_tail'] = (tails[key]+int(mc))/(tails['draws']+int(mc)) if tails['draws'] else ''
    out.append(row)


for k,n in sorted({(k,n) for k,n,u in data}):
    panel = panels[k,n]
    report(k,n,'all','all',panel)
    for u in sorted({v for t,c,v in data if (t,c)==(k,n)}):
        report(k,n,'unit',u,[r for r in panel if r[0]==u])
        report(k,n,'omit_unit',u,[r for r in panel if r[0]!=u])
    for d in sorted({r[1] for r in panel}):
        report(k,n,'omit_day',d,[r for r in panel if r[1]!=d])
write('summary',out)
