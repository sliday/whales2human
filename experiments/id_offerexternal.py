"""S24G transfer audit. Replay and conditional comparison adapted from offerstable 235d13d77."""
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
    with (here/f'id-offerexternal-{label}.csv').open('w',newline='') as f:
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
import openpyxl
from math import comb

path = root/'S24G/gero2016_identity_cues_ici.xlsx'
assert sha256(path.read_bytes()).hexdigest()=='832718e7a5802bfcd050b1146c04efff6baa59dd752018847f8c37b57d6ad6bc'
book = openpyxl.load_workbook(path,read_only=True,data_only=True)
sheet = iter(book.active.values)
header = next(sheet)
catalogues = {'S01':rows,'S24G':[]}
keys = defaultdict(list)


def all_gaps(r):
    return tuple(round(float(r[f'ICI{k}'] or 0),4) for k in range(1,10))


with s.open(encoding='utf-8-sig') as file:
    for r,(d,n,t,u,w,z,g) in zip(csv.DictReader(file),rows,strict=True):
        keys['S01'].append((d,n,z,all_gaps(r)))
for v in sheet:
    r = dict(zip(header,v))
    d = date(1899,12,30)+timedelta(days=int(r['Date']))
    n = int(r['nClicks'])
    t = (r['CodaName'] or '').upper()
    u = 'ADFJNRTUV'[int(r['Unit'])-1]
    w,z,g = str(r['WhaleID']),round(float(r['Length']),4),all_gaps(r)
    keys['S24G'].append((d,n,z,g))
    catalogues['S24G'].append((d,n,t,u,w,z,g[:n-1] if 3<=n<=10 else ()))
book.close()
indexes = {c:defaultdict(list) for c in catalogues}
for c,ks in keys.items():
    for j,k in enumerate(ks):
        indexes[c][k].append(j)
days = {c:{r[0] for r in v} for c,v in catalogues.items()}
names = {c:{r[4] for r in v if known(r[4])} for c,v in catalogues.items()}
new = days['S24G']-days['S01']
print('new dates and names',sorted(new),sorted(names['S24G']-names['S01']))
for c,v in catalogues.items():
    print(c,len(v),len(days[c]),len(names[c]),min(days[c]),max(days[c]))
print('multiplicity (workbook, S01) by key',Counter((len(v),len(indexes['S01'].get(k,[]))) for k,v in indexes['S24G'].items()))
def refit(ref,omit=None):
    return {i:center(remaining) for i,days in ref.items()
            if (remaining:=[v for d,v in days.items() if d!=omit])}


def decide(x,templates):
    if len(templates)<2:
        return '','','small','',''
    ranked = sorted((dist(x,v)**2,i) for i,v in templates.items())
    best,i = ranked[0]
    radius = min(dist(templates[i],v) for h,v in templates.items() if h!=i)/2
    reason = 'tie' if ranked[1][0]-best<=1e-12 else 'radius' if best**.5>=radius else 'issued'
    return i if reason=='issued' else '',i,reason,best**.5,radius


def replay(rows):
    copies = Counter((r[0],r[-1]) for r in rows)
    batches = defaultdict(lambda:defaultdict(list))
    for j,(d,n,t,u,w,length,g) in enumerate(rows):
        if (g and min(g)>0 and length>0 and copies[d,g]==1 and len(u)==1 and u.isalpha()
                and known(w) and t and 'NOISE' not in t):
            batches[d][u,t,n].append((w,tuple(i/sum(g) for i in g),j))
    history = defaultdict(lambda:defaultdict(dict))
    queries,trace = [],[]
    for d,batch in sorted(batches.items()):
        for (u,t,n),calls in batch.items():
            ref = history[u,t,n]
            full = refit(ref)
            deleted = {day:refit(ref,day) for day in sorted({s for dates in ref.values() for s in dates})}
            for w,x,j in calls:
                i,nearest,reason,distance,radius = decide(x,full)
                query = len(queries)+1
                issues = Counter()
                if i:
                    for day,roster in deleted.items():
                        winner,closest,why,delta,r = decide(x,roster)
                        flag = ('gone' if i not in roster else 'no_rival' if len(roster)<2 else
                                'same' if winner==i else 'switch' if winner else why)
                        issues[flag]+=1
                        trace.append(dict(query=query,day=d,original=i,omit=day,size=len(roster),
                                          nearest=closest,distance=delta,radius=r,issued=winner,flag=flag))
                two = bool(i and len(ref[i])>=2)
                support = two and not issues['no_rival']
                stable = bool(i and issues['same']==len(deleted))
                assert not stable or support
                assert not i or bool(issues['gone'])==(not two)
                stage = ('none' if not i else 'winner' if not two else 'rival' if not support else
                         'geometry' if not stable else 'stable')
                outcome = 'hit' if i==w else 'known_wrong' if w in full else 'open_wrong'
                queries.append(dict(row=j+2,query=query,day=d,unit=u,kind=t,n=n,name=w,known=int(w in full),
                    size=len(full),winner=i,days=len(ref[i]) if i else 0,distance=distance,radius=radius,
                    reason=reason,outcome=outcome if i else '',stage=stage,original=int(bool(i)),two=int(two),
                    support=int(support),stable=int(stable),
                    **{f:issues[f] for f in ('same','gone','no_rival','switch','tie')},
                    outside=issues['radius']))
            additions = defaultdict(list)
            for w,x,j in calls:
                additions[w].append(x)
            for w,values in additions.items():
                ref[w][d]=center(values)
    return queries,trace


queries = {}
for c,v in catalogues.items():
    q,trace = replay(v)
    queries[c] = {r['row']-2:r for r in q}
    print(c,'queries days names refits',len(q),len({r['day'] for r in q}),len({r['name'] for r in q}),len(trace))
    if c=='S01':
        assert len(q)==2676 and len(trace)==1573
        assert sum(r['stable'] and r['outcome']=='hit' for r in q)==55
    else:
        write('trace',trace)
    write(c,q)
a,b = queries['S01'],queries['S24G']
print('new eligible dates and names',sorted({r['day'] for r in b.values()}-{r['day'] for r in a.values()}),
      sorted({r['name'] for r in b.values()}-{r['name'] for r in a.values()}))
groups = defaultdict(list)
links = []
for j,k in enumerate(keys['S24G']):
    ix = indexes['S01'].get(k,[])
    if len(ix)!=1 or len(indexes['S24G'][k])!=1:
        continue
    i, = ix
    old,now = rows[i],catalogues['S24G'][j]
    same = old[2:5]==now[2:5]
    links.append(dict(day=k[0],s01=i+2,s24g=j+2,name1=old[4],name2=now[4],type1=old[2],type2=now[2],
                      unit1=old[3],unit2=now[3],eligible1=int(i in a),eligible2=int(j in b),
                      stage1=a.get(i,{}).get('stage',''),stage2=b.get(j,{}).get('stage',''),
                      winner1=a.get(i,{}).get('winner',''),winner2=b.get(j,{}).get('winner','')))
    if i in a and j in b:
        for c,r in [('S01',a[i]),('S24G',b[j])]:
            groups['common',c].append(r)
            if same:
                groups['unchanged',c].append(r)
write('links',[dict(s01=r['s01'],s24g=r['s24g'],
                    **{k+'_changed':int(r[k+'1']!=r[k+'2']) for k in ('name','type','unit')},
                    **{k:r[k] for k in ('eligible1','eligible2','stage1','stage2','winner1','winner2')})
               for r in links])
print('eligible S01/S24G links',Counter((v['eligible1'],v['eligible2']) for v in links))
for sub in (links,[v for v in links if v['eligible1'] and v['eligible2']]):
    print('changed name/type/unit',Counter(tuple(r[f+'1']!=r[f+'2'] for f in ('name','type','unit')) for r in sub))
    print('stable transitions',Counter((r['stage1']=='stable',r['stage2']=='stable') for r in sub))
for c,qs in queries.items():
    for r in qs.values():
        groups['all',c].append(r)
        if r['day'].year<=2010:
            groups['early',c].append(r)
        if c=='S24G' and r['day'] in new:
            groups['new',c].append(r)
        for f in ('day','name'):
            groups[c+'_'+f,r[f]].append(r)
    for f in ('day','name'):
        for omit in sorted({r[f] for r in qs.values()}):
            groups[c+'_omit_'+f,omit] = [r for r in qs.values() if r[f]!=omit]
rules = ['original','two','support','stable']
outcomes = ['hit','known_wrong','open_wrong']
summary,comparisons = [],[]
for (scope,value),sub in sorted(groups.items()):
    for rule in rules:
        kept = [v for v in sub if v[rule]]
        freq = Counter(v['outcome'] for v in kept)
        summary.append(dict(scope=scope,value=value,rule=rule,calls=len(sub),open_calls=sum(1-v["known"] for v in sub),issued=len(kept),
                            coverage=len(kept)/len(sub),precision=freq['hit']/len(kept) if kept else '',
                            **{f:freq[f] for f in outcomes}))
    for source,rule in [('original','two'),('original','support'),('original','stable'),('support','stable')]:
        perday = defaultdict(list)
        for r in sub:
            if r[source]:
                perday[r['day']].append(r)
        distribution = Counter({0:1})
        expected,seen = Counter(),Counter()
        varying = 0
        for rows_day in perday.values():
            k = sum(v[rule] for v in rows_day)
            m = len(rows_day)
            freq = Counter(v['outcome'] for v in rows_day)
            h = freq['hit']
            seen.update(v['outcome'] for v in rows_day if v[rule])
            for f in outcomes:
                expected[f]+=k*freq[f]/m
            possible = range(max(0,k+h-m),min(k,h)+1)
            varying+=len(possible)>1
            nxt = Counter()
            for a,num in distribution.items():
                for j in possible:
                    nxt[a+j]+=num*comb(h,j)*comb(m-h,k-j)
            distribution = nxt
        assert abs(sum(v*k for k,v in distribution.items())/distribution.total()-expected['hit'])<1e-8
        comparisons.append(dict(scope=scope,value=value,source=source,rule=rule,issued=seen.total(),
                                varying_days=varying,**{f:seen[f] for f in outcomes},
                                **{'expected_'+f:expected[f] for f in outcomes},
                                min_hits=min(distribution),max_hits=max(distribution),
                                upper_tail=sum(v for k,v in distribution.items() if k>=seen['hit'])/distribution.total()))
write('summary',summary)
write('comparisons',comparisons)

# Post hoc trace of decisions changing on common calls.
history_changes = []
for r in links:
    if not (r['eligible1'] and r['eligible2']):
        continue
    if (r['stage1']=='stable')==(r['stage2']=='stable'):
        continue
    for c,field in [('S01','s01'),('S24G','s24g')]:
        v = queries[c][r[field]-2]
        dates_used = Counter((q['name'],q['day']) for q in queries[c].values()
                             if q['day']<v['day'] and (q['unit'],q['kind'],q['n'])==
                             (v['unit'],v['kind'],v['n']))
        for (w,d),count in sorted(dates_used.items()):
            history_changes.append(dict(row=r[field],catalogue=c,query_day=v['day'],
                                        kind=v['kind'],template=w,train_day=d,calls=count))
write('changes',history_changes)
for field in ('day','name'):
    gains = [(r['hit']-r['expected_hit'],r['value']) for r in comparisons
             if r['scope']=='S24G_omit_'+field and r['source']=='support']
    print(field,'gain range',min(gains),max(gains))
