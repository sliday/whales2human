"""Earlier frozen references on matched S01 names."""
import csv
from collections import Counter, defaultdict
from datetime import datetime, date, timedelta
from hashlib import sha256
from math import dist
from pathlib import Path
from statistics import mean
import sys

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
s = root/'S01/DominicaCodas.csv'
assert sha256(s.read_bytes()).hexdigest()=='53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'
def write(label,records):
    with (here/f'id-pairdrift-{label}.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=records[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)

with s.open(encoding='utf-8-sig') as f:
    rows = []
    copies = Counter()
    for r in csv.DictReader(f):
        day = datetime.strptime(r['Date'].replace('-','/'),'%d/%m/%Y').date()
        if int(r['nClicks'])!=5:
            continue
        gaps = tuple(round(float(r[f'ICI{i}']),4) for i in range(1,5))
        copies[day,gaps]+=1
        w,u = r['IDN'],r['Unit']
        if (len(w)==4 and w.isdigit() and int(w)>0 and len(u)==1 and u.isalpha()
            and r['CodaType'].upper()=='5R1' and min(gaps)>0 and round(float(r['Duration']),4)>0):
            rows.append((day,u,w,gaps))
calls = defaultdict(list)
for d,u,w,g in rows:
    if copies[d,g]==1:
        calls[d,u,w].append(tuple(x/sum(g) for x in g))
assert sum(map(len,calls.values()))==488
def center(x):
    return tuple(map(mean,zip(*x)))


def decide(x,templates,w,u,units):
    costs = {i:dist(x,v)**2 for i,v in templates.items()}
    best = min(costs.values(),default=None)
    winners = [i for i,v in costs.items() if v-best<=1e-12]
    hit = int(w in winners)/len(winners) if winners else 0
    cross = mean(int(u not in units[i]) for i in winners) if winners else 0
    issued = False
    if len(templates)>=2 and len(winners)==1:
        i = winners[0]
        radius = min(dist(templates[i],v) for j,v in templates.items() if j!=i)/2
        issued = dist(x,templates[i])<radius
    return dict(calls=1,empty=int(not templates),one=int(len(templates)==1),
                competitive=int(len(templates)>=2),forced_right=hit,forced_wrong=int(bool(winners))-hit,
                forced_cross=cross,ties=int(len(winners)>1),right=issued*hit,wrong=issued*(1-hit),
                cross=issued*cross,abstain=int(not issued))


def gallery(mode,u,cutoff):
    ref = defaultdict(list)
    for (d,v,w),values in calls.items():
        if d<cutoff and (mode=='global' or u==v):
            ref[w].append(center(values))
    return {i:center(v) for i,v in ref.items()}


def evaluate(key,mode,cutoff,roster,stage):
    d,u,w = key
    scores = Counter()
    for x in calls[key]:
        scores.update(decide(x,roster,w,u,units))
    return dict(mode=mode,unit=u,name=w,day=d,era='early' if d<split else 'late',
                cutoff=cutoff,stage=stage,known=int(w in roster),size=len(roster),
                roster='_'.join(sorted(roster)),**scores)


def variants(key,mode,cutoff):
    d,u,w = key
    fixed = gallery(mode,u,cutoff)
    current = gallery(mode,u,d)
    assert w in fixed and cutoff<d and fixed.keys()<=current.keys()
    for update,add,stage in [(0,0,'fixed'),(1,0,'update'),(0,1,'expand'),(1,1,'daily')]:
        roster = current.copy() if add else {}
        roster.update({i:current[i] if update else v for i,v in fixed.items()})
        yield evaluate(key,mode,cutoff,roster,stage)


split = date(2011,1,1)
units = defaultdict(set)
for d,u,w in calls:
    units[w].add(u)
assert all(len(v)==1 for v in units.values())
daily,matched,yearly,summary = [],[],[],[]
metrics = ['forced_right','right','wrong','abstain']


def summarize(mode,group,stage,rows,weight='id',omit=''):
    byname = defaultdict(list)
    for r in rows:
        byname[r['name']].append(r)
    result = dict(mode=mode,group=group,stage=stage,weight=weight,omit=omit,
                  names=len(byname),dates=len({r['day'] for r in rows}),
                  exposures=sum(r['calls'] for r in rows))
    for f in metrics:
        result[f] = '' if not rows else (mean(mean(r[f]/r['calls'] for r in sub)
                        for sub in byname.values()) if weight=='id' else
                        sum(r[f] for r in rows)/result['exposures'])
    summary.append(result)


for mode in ('local','global'):
    data = {}
    for key in sorted(calls):
        d,u,w = key
        data[key] = evaluate(key,mode,d,gallery(mode,u,d),'daily')
        daily.append(data[key])
        if d>split and w in gallery(mode,u,split):
            yearly.extend(variants(key,mode,split))
    anchors = [key for key,r in data.items() if key[0]<split and r['known'] and r['size']>=2]
    targets = [key for key,r in data.items() if key[0]>=split and r['known'] and r['size']>=2]
    common = {k[2] for k in anchors}&{k[2] for k in targets}
    for era in ('early','late'):
        known = [r for r in data.values() if r['known'] and r['era']==era]
        competitive = [r for r in known if r['size']>=2]
        shared = [r for r in competitive if r['name'] in common]
        for group,sub in [('known',known),('competitive',competitive),('shared',shared)]:
            for wt in ['call','id']:
                summarize(mode,group,era,sub,wt)
    for key in anchors:
        if key[2] in common:
            matched.append(dict(data[key],stage='early'))
            for later in targets:
                if later[1:]==key[1:]:
                    matched.extend(variants(later,mode,key[0]))
    for group,table in [('matched',matched),('end2010',yearly)]:
        for stage in ['fixed','update','expand','daily']+(['early'] if group=='matched' else []):
            sub = [r for r in table if r['mode']==mode and r['stage']==stage]
            summarize(mode,group,stage,sub)
            summarize(mode,group,stage,sub,'call')
            if group=='matched':
                for w in sorted(common):
                    summarize(mode,group,stage,[r for r in sub if r['name']!=w],omit=w)
                for w in sorted(common):
                    summarize(mode,'id_'+w,stage,[r for r in sub if r['name']==w])
write('daily',daily)
write('matched',matched)
write('end2010',yearly)
write('summary',summary)
