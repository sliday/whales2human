"""Counterfactual half-separation radii on the frozen J panel."""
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
    with (here/f'id-pairabsence-{label}.csv').open('w',newline='') as f:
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
        if length>0 and min(g)>0 and copies[d,g]==1:
            data[w][d].append((tuple(i/sum(g) for i in g),(length,)))

radii,events = [],[]
summary = defaultdict(Counter)
for j,model in enumerate(['shape','duration']):
    full = {w:center([center([v[j] for v in group]) for d,group in dates.items() if d.year<=2010])
            for w,dates in data.items()}
    assert set(full)=={'5978','5979','5981','5987'}
    for w,dates in sorted(data.items()):
        if not any(d.year>=2014 for d in dates):
            continue
        roster = {i:x for i,x in full.items() if i!=w}
        panel = 'repeat' if w!='5979' else 'single'
        for i in sorted(roster):
            old,a = radius(full,i)
            new,b = radius(roster,i)
            assert new>=old>0
            radii.append(dict(model=model,deleted=w,candidate=i,old_rival=a,new_rival=b,
                              old=old,new=new,factor=new/old))
        for d,group in sorted(dates.items()):
            if d.year<2014:
                continue
            for index,v in enumerate(group,1):
                costs = {i:dist(v[j],x) for i,x in full.items()}
                def closest(names):
                    ranked = sorted((costs[i],i) for i in names)
                    assert ranked[1][0]**2-ranked[0][0]**2>1e-12
                    return ranked[0][1]
                before = closest(full)
                winner = closest(roster)
                old = radius(full,winner)[0]
                new = radius(roster,winner)[0]
                issued = costs[before]<radius(full,before)[0]
                fixed = costs[winner]<old
                revised = costs[winner]<new
                added = revised and not fixed
                assert fixed==(issued and before!=w)
                assert not fixed or revised
                events.append(dict(model=model,panel=panel,day=d,name=w,index=index,
                    full_choice=before,full_issue=int(issued),after_choice=winner,
                    removed_dist=costs[w],winner_dist=costs[winner],old=old,new=new,
                    old_ratio=costs[winner]/old,new_ratio=costs[winner]/new,
                    fixed=int(fixed),revised=int(revised),added=int(added)))
                for scope,value in [('all','all'),('name',w),('day',d),('winner',winner),
                                    ('name_winner',w+'_'+winner)]:
                    summary[model,panel,scope,value].update(calls=1,full_hit=int(issued and before==w),
                        full_wrong=int(issued and before!=w),forced_switch=int(before!=winner),
                        larger=int(new>old),fixed=int(fixed),revised=int(revised),added=int(added),
                        added_switch=int(added and before!=winner),added_same=int(added and before==winner))
assert summary['shape','repeat','all','all']['revised']==25
assert summary['duration','repeat','all','all']['revised']==6
write('radii',radii)
write('events',events)
write('summary',[dict(model=m,panel=p,scope=s,value=v,**stats)
                 for (m,p,s,v),stats in sorted(summary.items())])
