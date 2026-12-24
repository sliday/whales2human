"""S01 first-date sensitivity to earlier unassigned names. Parser from unitfirst a0f896b2e."""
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
    with (here/f'id-unitunlabeled-{label}.csv').open('w',newline='') as f:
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
        k = {'unit':u,'duration':u,'type':t,'individual':(u,w)}[field]
        daily[k][d].append(z if field=='duration' else x)
    return {k:center([center(v) for v in m.values()]) for k,m in daily.items()}


def winner(x,model,individual=False):
    distances = defaultdict(lambda:float('inf'))
    for k,v in model.items():
        u = k[0] if individual else k
        distances[u] = min(distances[u],dist(x,v)**2)
    return best(distances)


sys.path.insert(0,str(here/'unit-drift'))
from association import rows as workbook, SHA

first = {}
raw,named = defaultdict(set),defaultdict(set)
for d,n,t,u,w,z,g in rows:
    if len(u)==1 and u.isalpha():
        raw[d].add(u)
    if known(w) and w!='9999':
        first[w] = min(first.get(w,d),d)
        if len(u)==1 and u.isalpha():
            named[d].add(u)

directory = root/'independentset'
roster = defaultdict(set)
photos = defaultdict(set)
clusters = defaultdict(set)
for r in workbook(directory/'units.xlsx',SHA[1]):
    if r['Social Unit'] not in (None,'None'):
        roster[str(r['Individual'])].add(r['Social Unit'])
for r in workbook(directory/'photo.xlsx',SHA[0]):
    d = r['DateTime'].date()
    w = str(r['IDN'])
    if r['Class']=='M' or not w.isdigit() or int(w)<=0 or len(roster[w])!=1:
        continue
    photos[d].update(roster[w])
    c = str(r['Cluster'])
    if c.isdigit() and int(c)>0:
        clusters[d,c].update(roster[w])
mixed_clusters = {d for (d,c),v in clusters.items() if len(v)>1}
tagfile = root/'S19A/retagged.csv'
assert sha256(tagfile.read_bytes()).hexdigest()=='17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
with tagfile.open() as f:
    tags = {r['codaNUM2018']:r for r in csv.DictReader(f)}
assert len(tags)==3933
with s.open(encoding='utf-8-sig') as f:
    numbers = {j:r['codaNUM2018'] for j,r in enumerate(csv.DictReader(f),2)}

batches = defaultdict(list)
for j,(d,n,t,u,w,z,g) in enumerate(rows,2):
    if (w in first or w=='0') and len(u)==1 and u.isalpha() and g and min(g)>0 and z>0 and copies[d,g]==1:
        batches[d].append((j,n,u,w,t,tuple(i/sum(g) for i in g),(z,)))

out = []
history = {m:defaultdict(list) for m in ('named','all','single')}
donors = defaultdict(set)
used,restored = set(),set()
source_days = set()
methods = ('shape','duration','calls','dates')
for day,batch in sorted(batches.items()):
    for n in sorted({n for j,n,u,w,*_ in batch if first.get(w)==day}):
        for mode,bank in history.items():
            ref = bank[n]
            counts = Counter(u for d,u,*_ in ref)
            dates = Counter(u for d,u in {(d,u) for d,u,*_ in ref})
            units = set(counts)
            shapes = models(ref,'unit')
            lengths = models(ref,'duration')
            for j,k,u,w,t,x,z in batch:
                if n!=k or first.get(w)!=day:
                    continue
                prev = {v for d,v,*_ in history['named'][n]}
                if mode=='all':
                    for v in units:
                        used.update(donors[n,v])
                    if u not in prev and u in units and len(units)>=2:
                        restored.update(donors[n,u])
                        for donor in donors[n,u]:
                            source_days.add((w,day,n,u,rows[donor-2][0]))
                original = u in prev and len(prev)>=2
                supported = u in units and len(units)>=2
                status = ('common' if original else 'new_missing' if supported and u not in prev else
                          'new_rival' if supported else 'absent' if u not in units else 'alone')
                choices = dict.fromkeys(methods,'')
                if len(units)>=2:
                    choices.update(shape=winner(x,shapes),duration=winner(z,lengths),
                                   calls=best({v:-a for v,a in counts.items()}),
                                   dates=best({v:-a for v,a in dates.items()}))
                out.append(dict(row=j,day=day,unit=u,name=w,n=n,mode=mode,status=status,
                                prev_missing=int(u not in prev),missing=int(u not in units),
                                size=len(units),units=' '.join(sorted(units)),**choices))
    for j,n,u,w,t,x,z in batch:
        if not t or 'NOISE' in t:
            continue
        if w=='0':
            donors[n,u].add(j)
        for mode,bank in history.items():
            if w!='0' or mode=='all' or (mode=='single' and len(raw[day])==1):
                bank[n].append((day,u,w,t,x,z))
write('queries',out)
baseline = {r['row']:r for r in out if r['mode']=='named'}
assert len(baseline)==859
with Path(sys.argv[2]).open() as f:
    original = list(csv.DictReader(f))
assert len(original)==len(baseline)
for r in original:
    b = baseline[int(r['row'])]
    assert all(str(b[k])==r[k] for k in (*methods,'name','unit','day','size','units'))

audit = []
for j in sorted(used):
    d,n,t,u,w,z,g = rows[j-2]
    a = tags.get(numbers[j],{})
    status = ('none' if not photos[d] else 'other_only' if u not in photos[d] else
              'same_only' if len(photos[d])==1 else 'both')
    audit.append(dict(row=j,number=numbers[j],day=d,unit=u,n=n,restore=int(j in restored),
                      mixed=int(len(raw[d])>1),peer=int(u in named[d]),photos=status,
                      photo_mixed=int(len(photos[d])>1),mixed_cluster=int(d in mixed_clusters),
                      tag=a.get('Tag',''),tag_unit=a.get('Unit',''),focal=a.get('Focal',''),tag_id=a.get('IDN','')))
daily = defaultdict(Counter)
for v in audit:
    daily[v['day']]['used'] += 1
    for field in ('restore','mixed','peer','photo_mixed','mixed_cluster'):
        daily[v['day']][field] += v[field]
write('audit',[dict(day=d,**daily[d]) for d in sorted(daily)])
source_rows = []
for w,d,n,u,donor_day in sorted(source_days):
    sub = [v for v in audit if v['day']==donor_day and v['unit']==u and v['n']==n]
    source_rows.append(dict(name=w,day=d,n=n,unit=u,prior=donor_day,count=len(sub),
                            **{k:sub[0][k] for k in ('mixed','peer','photos','mixed_cluster')}))
write('donors',source_rows)
for key,block in [('used',audit),('restore',[v for v in audit if v['restore']])]:
    print(key,len(block),len({v['day'] for v in block}))
    for f in ('mixed','peer','photos','photo_mixed','mixed_cluster','focal'):
        for label in sorted({v[f] for v in block}):
            sub = [v for v in block if v[f]==label]
            print(f,label,len(sub),len({v['day'] for v in sub}))
    print('tag agreement',Counter((v['unit']==v['tag_unit'],v['focal'],v['tag_id']) for v in block if v['tag']))
byrow = {(r['row'],r['mode']):r for r in out}
groups = defaultdict(list)
for r in out:
    expanded = byrow[r['row'],'all']['status']
    cuts = [('all','all'),('status',r['status']),('expanded',expanded),('day',r['day']),
            ('name',r['name']),('missing',r['missing']),('prev_missing',r['prev_missing'])]
    if expanded in ('common','new_rival','new_missing'):
        cuts.extend([(expanded+'_day',r['day']),(expanded+'_name',r['name'])])
    if r['status'].startswith('new'):
        cuts.extend([('new','all'),('new_day',r['day']),('new_name',r['name'])])
    if r['status'] in ('common','new_rival','new_missing'):
        cuts.append(('supported','all'))
    for cut,value in cuts:
        groups[cut,value,r['mode']].append(r)
summary = []
for (cut,value,mode),sub in sorted(groups.items()):
    for method in methods:
        ids,dates = defaultdict(list),defaultdict(list)
        count = Counter()
        for r in sub:
            before = baseline[r['row']][method]
            a = r[method]
            hit = int(a==r['unit'])
            ids[r['name']].append(hit)
            dates[r['day']].append(hit)
            count.update(hits=hit,wrong=int(bool(a) and not hit),refused=int(not a),
                         gained=int(hit and a!=before),lost=int(not hit and before==r['unit']))
        summary.append(dict(cut=cut,value=value,mode=mode,method=method,calls=len(sub),ids=len(ids),
                            days=len(dates),**count,by_id=mean(map(mean,ids.values())),
                            by_day=mean(map(mean,dates.values()))))
write('summary',summary)
