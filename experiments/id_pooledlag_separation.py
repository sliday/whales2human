"""One-day reference, all later queries, with or without a separation veto."""
import csv
from collections import defaultdict
from pathlib import Path
from statistics import median

here = Path(__file__).parent.resolve()
radius = 4.41


def identify(value,refs,veto):
    if len(refs)<2:
        return None
    nearest = sorted((abs(value-v),k) for k,v in refs.items())
    distance,name = nearest[0]
    if distance>radius or distance==nearest[1][0]:
        return None
    if veto and any(abs(refs[name]-v)<=2*radius for k,v in refs.items() if k!=name):
        return None
    return name


def assess(rows,refs,veto):
    counts = [0]*8
    for name,value in rows:
        decision = identify(value,refs,veto)
        if name in refs:
            other = {k:v for k,v in refs.items() if k!=name}
            counts[0]+=1
            counts[1]+=decision==name
            counts[2]+=decision is not None and decision!=name
            counts[3]+=decision is None
            counts[4]+=identify(value,other,veto) is not None
            counts[5]+=len(other)<2
        else:
            counts[6]+=1
            counts[7]+=decision is not None
    return counts


days = defaultdict(list)
with (here/'id-pooledlag-features.csv').open() as f:
    for r in csv.DictReader(f):
        days[r['day']].append((r['label'],float(r['x39'])))
libraries = {}
for d,rows in sorted(days.items()):
    names = sorted({n for n,_ in rows})
    if len(names)>=2:
        libraries[d] = {n:median(v for k,v in rows if k==n) for n in names}
        print('gallery',d,libraries[d])
first = min(libraries)
print('known right wrong withheld masked_issues forced_mask_abstentions absent false')
for mode in ('recent','fixed'):
    for veto in (False,True):
        total = []
        for d in sorted(days):
            if d<=first:
                continue
            g = first if mode=='fixed' else max(t for t in libraries if t<d)
            counts = assess(days[d],libraries[g],veto)
            total.append(counts)
            print(mode,veto,d,g,*counts)
            if d=='2005-02-18':
                for label in ('5703','5727'):
                    print(label,*assess([r for r in days[d] if r[0]==label],libraries[g],veto))
        print(mode,veto,'all',*map(sum,zip(*total)))
with (here/'id-pooledlag-later.csv').open() as f:
    later = list(csv.DictReader(f))
for ch in ('ch1','ch2'):
    for veto in (False,True):
        print('2007',ch,veto,*assess([(r['label'],float(r[ch])) for r in later],libraries[first],veto))
