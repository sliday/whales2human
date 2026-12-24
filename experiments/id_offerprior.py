"""Fixed-slot name information and historical controls."""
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
    with (here/f'id-offerprior-{label}.csv').open('w',newline='') as f:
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
from functools import lru_cache

path = Path(sys.argv[2])
assert sha256(path.read_bytes()).hexdigest()=='c4859878e435ef8f389be4e15e67be034dc8e43b22db98334488d73ffdf1ed39'
with path.open() as stream:
    queries = list(csv.DictReader(stream))
history = defaultdict(lambda:defaultdict(dict))
lengths = defaultdict(list)
records = []
index = 0


def mode(v):
    return [i for i in sorted(v) if v[i]==max(v.values())]


for d,batch in sorted(batches.items()):
    for (u,t,n),calls in batch.items():
        ref = history[u,t,n]
        templates = {i:center(list(days.values())) for i,days in ref.items()}
        for w,x in calls:
            r = queries[index]
            index+=1
            assert (r['day'],r['unit'],r['kind'],r['n'],r['name'],int(r['size']))==(str(d),u,t,str(n),w,len(ref))
            assert int(r['known'])==int(w in ref)
            if not int(r['support']):
                continue
            winner = min(ref,key=lambda i:dist(x,templates[i]))
            assert winner==r['winner']
            item = dict(query=index,day=d,unit=u,kind=t,n=n,name=w,known=int(w in ref),
                        winner=winner,stable=int(r['stable']),shape=int(w==winner),uniform=int(w in ref)/len(ref))
            for method,ranking in [('frequency',{i:sum(lengths[u,t,n,i]) for i in ref}),
                                   ('dates',{i:len(v) for i,v in ref.items()}),
                                   ('recency',{i:max(v) for i,v in ref.items()})]:
                chosen = mode(ranking)
                item[method] = int(w in chosen)/len(chosen)
                item[method+'_names'] = '_'.join(chosen)
            records.append(item)
        add = defaultdict(list)
        for w,x in calls:
            add[w].append(x)
        for w,v in add.items():
            ref[w][d]=center(v)
            lengths[u,t,n,w].append(len(v))
assert index==2676 and len(records)==129 and sum(r['stable'] for r in records)==73
write('queries',records)


def null(items):
    counts = Counter(r['winner'] for r in items)
    labels = sorted(counts)
    targets = [r['name'] for r in items]
    @lru_cache(None)
    def walk(left):
        if not any(left):
            return Counter({0:1})
        out = Counter()
        actual = targets[-sum(left)]
        for idx,c in enumerate(left):
            if c:
                nxt = left[:idx]+(c-1,)+left[idx+1:]
                for h,num in walk(nxt).items():
                    out[h+int(labels[idx]==actual)]+=num
        return out
    distribution = walk(tuple(counts[i] for i in labels))
    expected = sum(counts[w] for w in targets)/len(items)
    assert abs(sum(k*v for k,v in distribution.items())/distribution.total()-expected)<1e-10
    return distribution


def cell(r):
    return r['day'],r['unit'],r['kind'],r['n']


def groupby(items):
    groups = defaultdict(list)
    for r in items:
        groups[cell(r)].append(r)
    return groups


def summarize(sub,scope,key):
    days = defaultdict(list)
    for r in sub:
        days[r['day']].append(r)
    distn = Counter({0:1})
    bycell = groupby(sub)
    for group in bycell.values():
        new = Counter()
        for a,p in distn.items():
            for b,q in null(group).items():
                new[a+b]+=p*q
        distn = new
    hit = sum(r['shape'] for r in sub)
    row = dict(panel=panel,scope=scope,key=key,slots=len(sub),days=len(days),cells=len(bycell),
               varying=sum(len(null(g))>1 for g in bycell.values()),ids=len({r['name'] for r in sub}),
               min_hits=min(distn),max_hits=max(distn),assignments=distn.total(),
               upper_tail=sum(v for k,v in distn.items() if k>=hit)/distn.total() if sub else '')
    for f in ('shape','frequency','dates','recency','uniform','shuffle','oracle'):
        row[f] = sum(r[f] for r in sub)
        row[f+'_day'] = mean(mean(r[f] for r in day) for day in days.values()) if sub else ''
    row['mix'] = row['shuffle']-row['frequency']
    row['allocation'] = row['shape']-row['shuffle']
    summary.append(row)


summary,cells,selection,contributions = [],[],[],[]
for panel,subset in [('support',records),('stable',[r for r in records if r['stable']])]:
    for eligible in ['all','enrolled','open']:
        queries = [r.copy() for r in subset if eligible=='all' or r['known']==int(eligible=='enrolled')]
        strata = defaultdict(list)
        for k,sub in groupby(queries).items():
            counts = Counter(s['winner'] for s in sub)
            truth = Counter(s['name'] for s in sub)
            known_ids = {s['name'] for s in sub if s['known']}
            distribution = null(sub)
            for s in sub:
                s['shuffle'] = counts[s['name']]/len(sub)
                s['oracle'] = max((truth[w] for w in known_ids),default=0)/len(sub)
            cells.append(dict(panel=panel,subset=eligible,day=k[0],unit=k[1],kind=k[2],n=k[3],slots=len(sub),
                            truths=len(truth),known=len(known_ids),choices=len(counts),min_hits=min(distribution),
                            max_hits=max(distribution),assignments=distribution.total(),
                            **{f:sum(s[f] for s in sub) for f in ('shape','frequency','dates','recency','shuffle','oracle')}))
            if len(truth)>=2:
                strata['multiple'].extend(sub)
            if len(known_ids)>=2:
                strata['two_known'].extend(sub)
            if len(distribution)>1:
                strata['variable'].extend(sub)
        summarize(queries,eligible,'all')
        for label in ('multiple','two_known','variable'):
            summarize(strata[label],eligible,label)
        if eligible=='all':
            for key in ('day','name','kind'):
                for value in sorted({s[key] for s in queries}):
                    part = [r for r in queries if r[key]==value]
                    if key=='name':
                        contributions.append(dict(panel=panel,name=value,slots=len(part),
                            **{f:sum(v[f] for v in part) for f in ('shape','frequency','dates','recency','shuffle')}))
                        continue
                    summarize(part,key,value)
                    if key=='day':
                        summarize([r for r in queries if r[key]!=value],'omit',value)
for k,sub in groupby(records).items():
    kept = [v for v in sub if v['stable']]
    row = dict(day=k[0],unit=k[1],kind=k[2],n=k[3],support=len(sub),kept=len(kept))
    for f in ('shape','frequency','dates','recency','uniform'):
        row[f] = sum(v[f] for v in kept)
        row[f+'_random'] = len(kept)*mean(v[f] for v in sub)
    selection.append(row)
write('names',contributions)
write('selection',selection)
write('summary',summary)
write('cells',cells)
