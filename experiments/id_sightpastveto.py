"""Previous photo veto. Input parsing follows sightprior bb6f1f7f4."""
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
    with (here/f'id-sightpastveto-{label}.csv').open('w',newline='') as f:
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


def issue(costs,roster,radii):
    if len(roster)<2:
        return None
    best = min(costs[i] for i in roster)
    winners = [i for i in roster if costs[i]-best<=1e-12]
    if len(winners)==1 and costs[winners[0]]**.5<radii[winners[0]]:
        return winners[0]
    return None


def predict(x,templates,selected,subsets,radii):
    costs = {i:dist(x,v)**2 for i,v in templates.items()}
    full = issue(costs,templates,radii)
    def veto(roster):
        return int(full is not None and full in roster)
    def fixed(roster):
        answer = issue(costs,roster,radii)
        assert answer==(full if len(roster)>=2 and veto(roster) else None)
        return int(answer is not None)
    matched = mean(veto(part) for part in subsets)
    assert matched==(len(selected)/len(templates) if full else 0)
    return full,dict(full=int(full is not None),veto=veto(selected),fixed=fixed(selected),
                     random_veto=matched,random_fixed=mean(fixed(part) for part in subsets))


batches = defaultdict(lambda:defaultdict(list))
for d,n,t,u,w,length,g in rows:
    if (g and min(g)>0 and length>0 and copies[d,g]==1 and len(u)==1 and u.isalpha()
            and t and 'NOISE' not in t):
        batches[d][u,t,n].append((w,tuple(i/sum(g) for i in g)))
history = defaultdict(lambda:defaultdict(list))
groups = defaultdict(lambda:defaultdict(Counter))
membership = defaultdict(set)
last_unit = {}
stamps = []
for d,batch in sorted(batches.items()):
    chosen = {}
    for u in sorted({key[0] for key in batch}):
        members = {w for w in membership if membership[w]=={u}}
        stamp = max((s for s,p in photos.items() if s<d and members&p),default=None)
        lag = (d-stamp).days if stamp else None
        delay = ('none' if lag is None else 'one' if lag==1 else '2-7' if lag<=7 else
                 '8-30' if lag<=30 else 'over30')
        season = 'none' if not stamp else 'same' if stamp.year==d.year else 'cross'
        acoustic = 'none' if u not in last_unit else 'same' if last_unit[u].year==d.year else 'cross'
        selected = photos[stamp] if stamp else set()
        chosen[u] = (selected,delay,season,acoustic)
        stamps.append(dict(day=d,unit=u,acoustic_date=last_unit.get(u),photo_date=stamp,days=lag,
                           delay=delay,photo_year=season,acoustic_year=acoustic,
                           prior_members=' '.join(sorted(members)),seen=' '.join(sorted(members&selected))))
    for (u,t,n),calls in batch.items():
        ref = history[u,t,n]
        templates = {i:center(v) for i,v in ref.items()}
        selected,delay,season,acoustic = chosen[u]
        prior = templates.keys()&selected
        m,k = len(templates),len(prior)
        subsets = list(combinations(sorted(templates),k))
        radii = {i:min(dist(v,z) for j,z in templates.items() if j!=i)/2
                 for i,v in templates.items()} if m>=2 else {}
        for w,x in calls:
            answer,probs = predict(x,templates,prior,subsets,radii)
            if not known(w):
                continue
            state = 'known' if w in templates else 'open'
            size = ('no_photo' if delay=='none' else 'empty' if not k else
                    'singleton' if k==1 else 'competitive')
            cuts = [('all','all'),('lag',delay),('year',season),('size',size),
                    ('unit',u),('day',d),('acoustic',acoustic),
                    ('support','ineligible' if m<2 else size),
                    ('truth','open' if state=='open' else 'kept' if w in prior else 'lost')]
            for method,p in probs.items():
                obs = dict(calls=1,offers=p,withheld=1-p,hits=p*(answer==w),
                           wrong=p*(answer!=w),lost=int(state=='known' and w not in prior))
                for panel in [state,'all']:
                    for cut,value in cuts:
                        groups[panel,cut,value,method][d].update(obs)
    for (u,t,n),calls in batch.items():
        add = defaultdict(list)
        for w,x in calls:
            if known(w):
                membership[w].add(u)
                add[w].append(x)
                last_unit[u]=d
        for w,v in add.items():
            history[u,t,n][w].append(center(v))

out = []
for panel in ('all','known','open'):
    for method in probs:
        block = groups[panel,'all','all',method]
        for date_out in block:
            groups[panel,'omit_day',date_out,method] = {d:v for d,v in block.items() if d!=date_out}
for (panel,cut,value,method),byday in sorted(groups.items()):
    r = dict(panel=panel,cut=cut,value=value,method=method,dates=len(byday))
    for f in next(iter(byday.values())):
        r[f] = round(sum(v[f] for v in byday.values()),10)
        r[f+'_day'] = round(mean(v[f]/v['calls'] for v in byday.values()),10)
    if panel==cut=='all':
        assert r['calls']==2676 and r['lost']==340
        if method in ('full','fixed'):
            assert (r['hits'],r['wrong'])==dict(full=(164,247),fixed=(87,67))[method]
    out.append(r)
write('summary',out)
write('dates',stamps)
for panel in ('all','open'):
    sub = {(r['value'],r['method']):r for r in out if r['panel']==panel and r['cut']=='omit_day'}
    for metric in ('hits','wrong','hits_day','wrong_day'):
        for method in ('full','fixed','random_veto'):
            values = [round(v[metric]-sub[d,method][metric],10)
                      for (d,a),v in sub.items() if a=='veto']
            print(panel,metric,'veto minus',method,min(values),max(values))
