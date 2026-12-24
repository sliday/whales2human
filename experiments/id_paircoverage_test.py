"""Frozen classification on the only eligible 1+1+3 transfer panel."""
import csv
from collections import defaultdict, Counter
from math import dist
from pathlib import Path
from statistics import mean
import runpy

here = Path(__file__).resolve().parent
inventory = runpy.run_path(str(here/'id_paircoverage.py'))
write = inventory['write']
data = defaultdict(lambda:defaultdict(list))
for d,n,t,u,w,length,g in inventory['rows']:
    if (t,n)!=('1+1+3',5) or w not in inventory['catalog'][t,n,u]:
        continue
    dates = inventory['catalog'][t,n,u][w]
    if (d in dates['early'] or d in dates['late']) and inventory['copies'][d,g]==1 and length>0 and min(g)>0:
        data[u,w][d].append((tuple(x/sum(g) for x in g),(length,)))
assert sum(len(v) for dates in data.values() for v in dates.values())==602+783


def center(rows):
    return tuple(map(mean,zip(*rows)))


def evaluate(x,templates,w,wins):
    costs = {i:dist(x,v)**2 for i,v in templates.items()}
    choices = [i for i,v in costs.items() if v-min(costs.values())<=1e-12]
    wins.update(["_".join(choices) or "empty"])
    hit = int(w in choices)/len(choices) if choices else 0
    keep = False
    if len(choices)==1 and len(templates)>=2:
        i = choices[0]
        keep = dist(x,templates[i])<min(dist(templates[i],v) for j,v in templates.items() if i!=j)/2
    return dict(calls=1,forced=hit,forced_wrong=int(bool(choices))-hit,right=hit*keep,
                wrong=(1-hit)*keep,withheld=int(not keep))


records = []
summary = []
for j,method in enumerate(['shape','duration']):
    profiles = defaultdict(dict)
    for (u,w),dates in data.items():
        ref = [center([v[j] for v in values]) for d,values in dates.items() if d.year<=2010]
        if ref:
            profiles[u][w]=center(ref)
    assert len(profiles['J'])==4
    for (u,w),dates in sorted(data.items()):
        for d,values in sorted(dates.items()):
            if d.year<2014:
                continue
            prior = profiles[u]
            if u=='J':
                assert w in prior
                views = [('known',prior),('hidden',{i:v for i,v in prior.items() if i!=w})]
            elif w not in prior:
                views = [('unknown',prior)]
            else:
                continue
            for view,roster in views:
                scores,wins = Counter(),Counter()
                for v in values:
                    scores.update(evaluate(v[j],roster,w,wins))
                records.append(dict(method=method,view=view,unit=u,name=w,day=d,size=len(roster),
                                    roster='_'.join(sorted(roster)),**scores,
                                    forced_names=" ".join(f"{i}={v}" for i,v in sorted(wins.items()))))
    primary = [r for r in records if r['method']==method and r['view']=='known' and r['name']!='5979']
    assert len(primary)==4 and sum(r['calls'] for r in primary)==67
    for omit in ['']+sorted(r['day'] for r in primary):
        for name in ['all','5981','5987']:
            sub = [r for r in primary if r['day']!=omit and name in ('all',r['name'])]
            output = dict(method=method,omit=omit,name=name,days=len(sub))
            for metric in ('forced','right','wrong','withheld'):
                output[metric] = mean(mean(r[metric]/r['calls'] for r in sub if r['name']==w)
                                      for w in sorted({r['name'] for r in sub}))
            summary.append(output)
write('test-days',records)
write('test-balanced',summary)
