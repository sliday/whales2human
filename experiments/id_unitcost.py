"""Factorial replay using unitunlabeled 090706627 input screens."""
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
    with (here/f'id-unitcost-{label}.csv').open('w',newline='') as f:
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
def best(scores):
    low = min(scores.values(),default=0)
    winners = [k for k,v in scores.items() if v-low<=1e-12]
    return winners[0] if len(winners)==1 else ''


def models(ref,field):
    daily = defaultdict(lambda:defaultdict(list))
    for d,u,w,t,x,z in ref:
        k = u
        daily[k][d].append(z if field=='duration' else x)
    return {k:center([center(v) for v in m.values()]) for k,m in daily.items()}


def winner(x,model,individual=False):
    distances = defaultdict(lambda:float('inf'))
    for k,v in model.items():
        u = k[0] if individual else k
        distances[u] = min(distances[u],dist(x,v)**2)
    return best(distances)


first = {}
raw,named = defaultdict(set),defaultdict(set)
for d,n,t,u,w,z,g in rows:
    if len(u)==1 and u.isalpha():
        raw[d].add(u)
    if known(w) and w!='9999':
        first[w] = min(first.get(w,d),d)
        if len(u)==1 and u.isalpha():
            named[d].add(u)

batches = defaultdict(list)
for j,(d,n,t,u,w,z,g) in enumerate(rows,2):
    if (w in first or w=='0') and len(u)==1 and u.isalpha() and g and min(g)>0 and z>0 and copies[d,g]==1:
        batches[d].append((j,n,u,w,t,tuple(i/sum(g) for i in g),(z,)))

def panels(old,full):
    extra = {k:v for k,v in full.items() if k not in old}
    shifted = {k:full[k] for k in old}
    return dict(named=old,fill=old|extra,shift=shifted,all=full)


def diagnostic(old,full,u):
    true_only = {k:full[k] if k==u else v for k,v in old.items()}
    rivals_only = {k:full[k] if k!=u else v for k,v in old.items()}
    extra = {k:v for k,v in full.items() if k not in old}
    return dict(true_only=true_only,rivals_only=rivals_only,
                fill_true=true_only|extra,fill_rivals=rivals_only|extra)


with Path(sys.argv[2]).open() as f:
    reference = {(int(r['row']),r['mode']):r for r in csv.DictReader(f)}
history = defaultdict(list)
out = []
for day,batch in sorted(batches.items()):
    for n in sorted({n for j,n,u,w,*_ in batch if first.get(w)==day}):
        bank = history[n]
        for feature in ('shape','duration'):
            old = models([r for r in bank if r[2]!='0'],feature)
            full = models(bank,feature)
            options = panels(old,full)
            for j,k,u,w,t,x,z in batch:
                if n!=k or first.get(w)!=day:
                    continue
                q = x if feature=='shape' else z
                preds = {key:winner(q,model) if len(model)>=2 else ''
                         for key,model in (options|diagnostic(old,full,u)).items()}
                for key in ('named','all'):
                    expected = reference[j,key]
                    assert expected[feature]==preds[key]
                    assert expected['units']==' '.join(sorted(options[key]))
                    assert (str(day),u,w)==(expected['day'],expected['unit'],expected['name'])
                status = reference[j,'all']['status']
                out.append(dict(row=j,day=day,unit=u,name=w,n=n,feature=feature,status=status,
                                original=len(old),expanded=len(full),**preds))
    for j,n,u,w,t,x,z in batch:
        if t and 'NOISE' not in t:
            history[n].append((day,u,w,t,x,z))
assert len(out)==2*859
write('queries',out)
groups = defaultdict(list)
for r in out:
    panel = 'new' if r['status'].startswith('new') else r['status']
    cuts = [('all','all'),('panel',panel),('day',r['day']),('name',r['name']),
            (panel+'_day',r['day']),(panel+'_name',r['name'])]
    if panel=='new':
        cuts.append(('reason',r['status']))
    for scope,val in cuts:
        groups[scope,val,r['feature']].append(r)
stats = []
contrasts = []
for (scope,value,feature),block in sorted(groups.items()):
    scores = {}
    for mode in preds:
        by_day,by_id = defaultdict(list),defaultdict(list)
        counts = Counter()
        for r in block:
            y = r[mode]
            h = int(y==r['unit'])
            before = r['named']==r['unit']
            by_day[r['day']].append(h)
            by_id[r['name']].append(h)
            counts.update(hits=h,wrong=int(bool(y) and not h),refused=int(not y),
                          gained=int(h and not before),lost=int(not h and before))
        scores[mode]=dict(scope=scope,value=value,feature=feature,mode=mode,calls=len(block),
                          ids=len(by_id),days=len(by_day),**counts,
                          macro_id=mean(map(mean,by_id.values())),macro_day=mean(map(mean,by_day.values())))
        stats.append(scores[mode])
    for key in ('hits','wrong','refused','macro_id','macro_day'):
        a,b,c,d = [scores[m][key] for m in ('named','fill','shift','all')]
        contrasts.append(dict(scope=scope,value=value,feature=feature,metric=key,add_first=b-a,
                              shift_after=d-b,shift_first=c-a,add_after=d-c,interaction=d-b-c+a,
                              total=d-a))
write('summary',stats)
write('contrasts',contrasts)
