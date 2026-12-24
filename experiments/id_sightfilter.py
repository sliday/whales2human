"""Historical rhythm rosters filtered by retrospective photo lists."""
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
    with (here/f'id-sightfilter-{label}.csv').open('w',newline='') as f:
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
    for label,ref in [('fixed',templates),('revised',roster)]:
        issue = False
        if len(choices)==1 and len(roster)>=2:
            i = choices[0]
            radius = min(dist(templates[i],templates[z]) for z in ref if z!=i)/2
            issue = costs[i]**.5<radius
        out[label] = int(issue)
        out[label+'_hit'] = issue*hit
        out[label+'_wrong'] = issue*(1-hit)
        out[label+'_refuse'] = int(not issue)
    if not known(w):
        out = {k:v for k,v in out.items() if not k.endswith(('_wrong','_hit')) and k!='retained'}
    return out


batches = defaultdict(lambda:defaultdict(list))
for d,n,t,u,w,length,g in rows:
    if (g and min(g)>0 and length>0 and copies[d,g]==1 and len(u)==1 and u.isalpha()
            and t and 'NOISE' not in t):
        batches[d][u,t,n].append((w,tuple(i/sum(g) for i in g)))
history = defaultdict(lambda:defaultdict(list))
groups = defaultdict(lambda:defaultdict(Counter))
detail = defaultdict(Counter)
for d,batch in sorted(batches.items()):
    for (u,t,n),calls in batch.items():
        ref = history[u,t,n]
        templates = {i:center(v) for i,v in ref.items()}
        selected = sorted(templates.keys()&photos[d])
        m,k = len(ref),len(selected)
        subsets = list(combinations(sorted(templates),k))
        add = defaultdict(list)
        for w,x in calls:
            costs = {i:dist(x,v)**2 for i,v in templates.items()}
            full = score(costs,templates,templates,w)
            photo = score(costs,selected,templates,w)
            random = [score(costs,part,templates,w) for part in subsets]
            assert all(v['fixed']<=full['fixed'] for v in random)
            averages = {f:mean(v[f] for v in random) for f in full}
            state = 'known' if w in ref else 'open' if known(w) else 'unresolved'
            for method,metrics in [('full',full),('photo',photo),('random',averages)]:
                obs = dict(calls=1,visible=int(w in photos[d] and known(w)),initial=int(m>=2),
                           competitive=int(k>=2),empty=int(k==0),singleton=int(k==1),**metrics)
                detail[d,u,t,n,w,state,m,k,method].update(obs)
                cuts = [('all','all'),('era','early' if d.year<=2010 else 'late'),
                        ('day',d),('unit',u),('coverage',int(bool(photos[d]))),
                        ('changed',int(k<m)),('common',int(k>=2)),
                        ('changed_common',int(2<=k<m)),('initial',int(m>=2))]
                for panel in [state]+(['named'] if known(w) else []):
                    for cut,value in cuts:
                        groups[panel,cut,value,method][d].update(obs)
            if known(w):
                add[w].append(x)
        for w,v in add.items():
            ref[w].append(center(v))
output = []
for (panel,cut,value,method),byday in sorted(groups.items()):
    record = dict(panel=panel,cut=cut,value=value,method=method,days=len(byday))
    for field in next(iter(byday.values())):
        record[field] = round(sum(s[field] for s in byday.values()),8)
        record[field+'_rate'] = round(mean(s[field]/s['calls'] for s in byday.values()),8)
    output.append(record)
write('summary',output)
write('cells',[dict(day=d,unit=u,kind=t,n=n,name=w,panel=p,prior=m,filtered=k,method=a,**s)
               for (d,u,t,n,w,p,m,k,a),s in sorted(detail.items(),key=lambda item:-len(item[1]))])
