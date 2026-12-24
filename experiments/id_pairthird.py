"""Individual decisions using contextpairs cells and paired reference scores."""
from collections import Counter, defaultdict
from datetime import date, timedelta
from hashlib import sha256
from math import dist
from itertools import combinations
from pathlib import Path
from statistics import mean
import csv
import sys
import openpyxl

here = Path(__file__).resolve().parent
path = Path(sys.argv[1])/'S24G/gero2016_identity_cues_ici.xlsx'
assert sha256(path.read_bytes()).hexdigest()=='832718e7a5802bfcd050b1146c04efff6baa59dd752018847f8c37b57d6ad6bc'
book = openpyxl.load_workbook(path,read_only=True,data_only=True)
sheet = iter(book.active.values)
header = next(sheet)
pool = '6070/6068'
rows = []
copies = Counter()
first = {}
for v in sheet:
    r = dict(zip(header,v))
    day = date(1899,12,30)+timedelta(days=int(r['Date']))
    name = str(r['WhaleID'])
    n = int(r['nClicks'])
    key = (int(r['Unit']),r['CodaName'],n)
    gaps = tuple(round(float(r[f'ICI{i}']),4) for i in range(1,n))
    duration = round(float(r['Length']),4)
    copies[day,gaps]+=1
    first[name] = min(first.get(name,day),day)
    rows.append((day,name,key,gaps,duration))
book.close()
assert len(rows)==4116 and len(first)==18
pool_days = {d for d,w,*_ in rows if w==pool}
assert len(pool_days)==5


def write(label,records):
    with (here/f'id-pairthird-{label}.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=records[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)


def center(v):
    return tuple(map(mean,zip(*v)))

catalog = defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
for day,w,key,g,t in rows:
    u,k,n = key
    if not (len(w)==4 and w.isdigit() and int(w)>0 and k and k!='NOISE'):
        continue
    if 3<=n<=10 and t>0 and min(g)>0 and copies[day,g]==1:
        catalog[key][w][day].append((tuple(x/sum(g) for x in g),(t,)))


def decide(x,templates,target):
    scores = {w:dist(x,v)**2 for w,v in templates.items()}
    best = min(scores.values())
    winners = [w for w,s in scores.items() if s-best<=1e-12]
    win = winners[0]
    hit = int(target in winners)/len(winners)
    radius = min(dist(templates[win],v) for w,v in templates.items() if w!=win)/2
    issue = int(len(winners)==1 and dist(x,templates[win])<radius)
    return hit,issue*hit,issue*(1-hit),1-issue


def run(omit=None):
    records = []
    for (u,k,n),ids in sorted(catalog.items()):
        dates = sorted({d for w in ids for d in ids[w]})
        for early,late in combinations(dates,2):
            prior = sorted(w for w in ids if early in ids[w] and w!=omit)
            if len(prior)<2:
                continue
            later = sorted(w for w in ids if late in ids[w] and w!=omit)
            shared = sorted(set(prior)&set(later))
            for pair in [()]+list(combinations(shared,2)):
                for w in pair or later:
                    status = 'known' if w in prior else 'first' if first[w]==late else 'absent'
                    r = dict(group='ADFJNRTUV'[u-1]+'_'+k,n=n,early=early,late=late,
                             prior='_'.join(prior),size=len(prior),pair='_'.join(pair),
                             name=w,status=status,calls=len(ids[w][late]))
                    for j,model in enumerate(('shape','duration')):
                        templates = {s:center([x[j] for x in ids[s][early]]) for s in prior}
                        for route,keys in [('full',prior),('binary',pair)]:
                            if not keys:
                                continue
                            roster = {s:templates[s] for s in keys}
                            scores = [decide(x[j],roster,w) for x in ids[w][late]]
                            for label,v in zip(('forced','correct','wrong','refused'),zip(*scores)):
                                r[model+'_'+route+'_'+label] = sum(v)
                    records.append(r)
    return records


base = run()
fields = [s for s in max(base,key=len) if s.startswith(('shape_','duration_'))]
write('cells',[{**r,**{s:r.get(s,'') for s in fields}} for r in base])
summary = []


def report(rows,panel,split,value):
    for sample in ['paired','expanded','all','known','missing','first','three','three_known','three_missing']:
        def eligible(r):
            if r['pair']:
                return sample=='paired' or (sample=='expanded' and r['size']>=3)
            known = r['status']=='known'
            return {'all':True,'known':known,'missing':not known,'first':r['status']=='first',
                    'three':r['size']>=3,'three_known':r['size']>=3 and known,
                    'three_missing':r['size']>=3 and not known}.get(sample,False)
        sub = [r for r in rows if eligible(r)]
        days = defaultdict(lambda:defaultdict(list))
        unique = {}
        for r in sub:
            days[r['late']][r['group'],r['n'],r['early'],r['pair']].append(r)
            unique[r['late'],r['group'],r['n'],r['name']] = r['calls']
        out = dict(panel=panel,split=split,value=value,sample=sample,days=len(days),
                   cells=sum(map(len,days.values())),ids=len({r['name'] for r in sub}),
                   calls=sum(unique.values()),exposures=sum(r['calls'] for r in sub))
        for f in fields:
            out[f] = out[f+'_count'] = ''
            if sub and f in sub[0]:
                out[f] = round(mean(mean(mean(r[f]/r['calls'] for r in v)
                                    for v in day.values()) for day in days.values()),8)
                out[f+'_count'] = sum(r[f] for r in sub)
        summary.append(out)


for panel in ['all','U_5R1']:
    def select(data):
        return [r for r in data if panel=='all' or r['group']==panel]
    sub = select(base)
    report(sub,panel,'total','all')
    for d in sorted({r[key] for r in sub for key in ('early','late')}):
        report([r for r in sub if d not in (r['early'],r['late'])],panel,'omit_day',d)
    for w in sorted({s for r in sub for s in r['prior'].split('_')+[r['name']]}):
        report(select(run(w)),panel,'omit_id',w)
assert summary[0]['cells']==42 and summary[0]['shape_binary_forced']==.62997374
write('summary',summary)
