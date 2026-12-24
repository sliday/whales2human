"""Audit historical timing templates and March 2 offers."""
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import csv
import sys

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
sys.path.insert(0,str(here))
import pulse_portability as pp
from shortlist import csv_rows, INPUT


def read(name,pin,key):
    rows = csv_rows(root,name,pin)
    data = {r[key]:r for r in rows}
    assert len(data)==len(rows)
    return data


def write(label,rows):
    with (here/f'id-offerlabels-{label}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


s = read('S01/DominicaCodas.csv','53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45','codaNUM2018')
tag = read('S19A/retagged.csv',pp.PIN,'codaNUM2018')
md = read('S58B/codamd.csv',INPUT['S58B/codamd.csv'],'codanum')
sp = read('S58B/codasp.csv','770af6f8057d6b88ccbf18b815015955795cbd7b20ae65733153d28cf117cb5b','codanum')
assert (root/'S19A/retagged.csv').read_bytes()==(root/'S19A/dswp-2014-2016-retagged-maor-2025.csv').read_bytes()
assert sp.keys()==md.keys()
assert all(all(sp[i][f]==md[i][f] for f in ('whale','focal','codatype')) for i in md)
sys.argv = [sys.argv[0],str(root/'S19A/retagged.csv')]
tagpairs,_,_ = pp.load()
index = dict(enumerate(tag,2))
links = defaultdict(set)
wide = set()
for left,right in tagpairs:
    _,aligned = pp.linked(left,right)
    for a,b in aligned:
        i,j = index[a.line],index[b.line]
        links[i].add(j)
        links[j].add(i)
assert sum(map(len,links.values()))==610
# Reproduce #1057 using the original tag-prefix and exact decimal rule.
groups = defaultdict(list)
for i,r in tag.items():
    n = int(r['nClicks'])
    if r['Focal']=='1.0' and r['Whale']=='1' and n<=41:
        groups[r['Tag'][2:5],n].append((i,r['Tag'],[Decimal(r[f'ICI{k}']) for k in range(1,n)]))
for items in groups.values():
    for (i,a,x),(j,b,y) in combinations(items,2):
        if a!=b and all(abs(v-w)<=Decimal('.002') for v,w in zip(x,y)):
            wide.update((i,j))
assert len(wide)==109
def day(r):
    return datetime.strptime(r['Date'].replace('מרץ','03').replace('מאי','05').replace('/','-'),'%d-%m-%Y').date()


def classify(i):
    if i not in tag:
        return 'absent'
    a,b = s[i],tag[i]
    if b['IDN'] in ('','0','9999') or a['IDN']=='9999' or b['Name'] in ('','UNID'):
        return 'placeholder'
    if (b['Focal'],b['Whale'],b['IDN'],day(b),b['Unit'])!=('1.0','1',a['IDN'],day(a),a['Unit']):
        return 'conflict'
    if a['nClicks']!=b['nClicks'] or any(abs(float(a[f])-float(b[f]))>.001 for f in
                                         ["Duration"]+[f"ICI{k}" for k in range(1,int(a["nClicks"]))]):
        return 'timing'
    if i not in md:
        return 'missing_spectral'
    if not md[i]['whale']:
        return 'blank_spectral'
    if md[i]['whale']!=b['Name'] or md[i]['focal']!='True':
        return 'conflict'
    if abs(float(md[i]['Duration'])-float(b['Duration']))>.001:
        return 'timing'
    return 'agree'


def views(i):
    if not links[i]:
        return 'single_view'
    other = {tag[j]['Focal'] for j in clusters[i]-{i}}
    if '1.0' in other:
        return 'double'
    return 'complement' if other=={'0.0'} else 'incomplete'


from math import dist
from statistics import mean
from itertools import product


def center(v):
    return tuple(map(mean,zip(*v)))


def parse(r):
    n = int(r['nClicks'])
    g = tuple(round(float(r[f'ICI{k}'] or 0),4) for k in range(1,n)) if 3<=n<=10 else ()
    return day(r),g


target = datetime(2015,3,2).date()
parsed = {i:parse(r) for i,r in s.items()}
copies = Counter(parsed.values())
eligible = {}
for i,(d,g) in parsed.items():
    r = s[i]
    w,u,t = r['IDN'],r['Unit'],r['CodaType'].upper()
    if (g and min(g)>0 and round(float(r['Duration']),4)>0 and len(u)==1 and u.isalpha()
            and len(w)==4 and w.isdigit() and int(w)>0 and t and 'NOISE' not in t):
        eligible[i] = (u,t,len(g)+1)
queries = {i:c for i,c in eligible.items() if parsed[i][0]==target and copies[parsed[i]]==1}
cells = set(queries.values())
audit = {i:c for i,c in eligible.items() if parsed[i][0]<=target and c in cells}
train = {i:c for i,c in audit.items() if parsed[i][0]<target and copies[parsed[i]]==1}
clusters = {}
for i in audit:
    nodes = {i}
    pending = [i]
    while pending:
        for j in links[pending.pop()]-nodes:
            nodes.add(j)
            pending.append(j)
    clusters[i] = frozenset(nodes)
times = {}
for t in sorted({tag[i]['Tag'] for i in queries if i in tag}):
    prev = -1e20
    group = 0
    for start,i in sorted((float(tag[i]['TsTo']),i) for i in queries if tag[i]['Tag']==t):
        group += start-prev>30
        times[i] = (t,group)
        prev = start
records = []
for i,c in audit.items():
    r = tag.get(i,{})
    peers = sorted(clusters[i]-{i})
    records.append(dict(number=i,date=parsed[i][0],unit=c[0],kind=c[1],n=c[2],name=s[i]['IDN'],
                       role='train' if i in train else 'test' if i in queries else 'duplicate',
                       tag=r.get('Tag'),onset=r.get('TsTo'),cluster=times.get(i,('',None))[1],
                       tag_type=r.get('ELKI2name'),alternative=r.get('guy_coda_type'),
                       spectral_type=md.get(i,{}).get('codatype'),metadata=classify(i),
                       view=views(i),wide=int(i in wide),others=' '.join(peers),
                       focal=r.get('Focal'),whale=r.get('Whale'),
                       other_focal=' '.join(tag[j]['Focal'] for j in peers),
                       other_id=' '.join(tag[j]['IDN'] for j in peers)))
write('audit',[{k:r[k] for k in ('number','role','cluster','metadata','view','wide')} for r in records])
print('exclusions',Counter((r['date'],r['kind'],r['name']) for r in records if r['role']=='duplicate'))
for panel in (train,queries):
    print('panel',len(panel),len({clusters[i] for i in panel}))
    print(Counter((s[i]['IDN'],tag.get(i,{}).get('Tag'),classify(i),views(i),i in wide) for i in panel))
    print(Counter((s[i]['IDN'],panel[i][1],views(i)) for i in panel))
print('test clusters',Counter(times.values()))
double = {i for i in train if views(i)=='double'}
linked = {i for i in train if links[i]}
missing = {i for i in train if classify(i)!='agree'}
options = dict(full=set(),dual=double,linked=linked,wide=wide&train.keys(),metadata=missing,
               union=linked|missing|(wide&train.keys()))
pairs = sorted(set(tuple(sorted(clusters[i])) for i in double))
print('dual pairs',pairs)
if len(pairs)<=12 and pairs and all(len(p)==2 for p in pairs):
    for k,drop in enumerate(product(*pairs)):
        options[f'one_{k}'] = set(drop)&train.keys()
x = {i:tuple(z/sum(parsed[i][1]) for z in parsed[i][1]) for i in audit}
rows = []
predictions = {i:dict(number=i,name=s[i]['IDN'],kind=c[1]) for i,c in queries.items()}
for method,drop in options.items():
    grouped = defaultdict(list)
    for i,c in train.items():
        if i not in drop:
            grouped[c,s[i]['IDN'],parsed[i][0]].append(x[i])
    daily = defaultdict(list)
    for (c,w,d),v in grouped.items():
        daily[c,w].append(center(v))
    models = defaultdict(dict)
    for (c,w),v in daily.items():
        models[c][w] = center(v)
    counts = defaultdict(Counter)
    for i,c in queries.items():
        model = models[c]
        name = ''
        if len(model)>=2:
            costs = {w:dist(x[i],v)**2 for w,v in model.items()}
            best = min(costs.values())
            choices = [w for w in model if costs[w]-best<=1e-12]
            w = choices[0]
            if len(choices)==1 and best**.5<min(dist(model[w],v) for j,v in model.items() if w!=j)/2:
                name = w
        predictions[i][method] = name
        before = predictions[i]['full']
        assert s[i]['IDN'] not in model
        counts[c].update(calls=1,offers=int(bool(name)),withdrawn=int(bool(before) and not name),
                         added=int(bool(name) and not before),switched=int(bool(name and before) and name!=before),
                         offer5719=int(name=='5719'),offer5720=int(name=='5720'))
    for c,v in sorted(counts.items()):
        names = Counter(s[i]['IDN'] for i in train if i not in drop and train[i]==c)
        rows.append(dict(method=method,unit=c[0],kind=c[1],n=c[2],train5719=names['5719'],
                         train5720=names['5720'],**v))
    print(method,len(drop),dict(sum(counts.values(),Counter())))
write('predictions',list(predictions.values()))
write('summary',rows)
assert sum(bool(v['full']) for v in predictions.values())==138

# Post hoc support audit including pre-screen events.
for left,right in tagpairs:
    if left[0].day!='2014-106' and left[0].day!='2015-061':
        continue
    candidates = pp.candidates(left,right)
    unique,aligned = pp.linked(left,right)
    print('raw pair',left[0].tag,right[0].tag,len(left),len(right),len(candidates),unique,len(aligned))
    for label,edges in [('possible',candidates),('supported',aligned)]:
        print(label,Counter((a.credit,b.credit) for a,b in edges))
        for a,b in edges:
            i,j=index[a.line],index[b.line]
            print(label,i,j,a.credit,b.credit,[(s[k]['CodaType'],s[k]['IDN'],copies[parsed[k]],k in audit) for k in (i,j) if k in s])
for stamp in ('2014-106','2015-061'):
    print(stamp,Counter((r['Tag'],r['Focal'],r['Whale']) for r in tag.values()
                        if r['Date'][-4:]+'-'+r['Tag'][2:5]==stamp))
for method in ('full','metadata'):
    bygroup = defaultdict(list)
    for i,r in predictions.items():
        bygroup[times[i]].append(int(bool(r[method])))
    rates = [mean(v) for v in bygroup.values()]
    print(method,'clusters with offers, equal-cluster, omission range',sum(r>0 for r in rates),
          mean(rates),min((sum(rates)-r)/(len(rates)-1) for r in rates),
          max((sum(rates)-r)/(len(rates)-1) for r in rates))
print('type matches',Counter((r['role'],r['kind']==r['tag_type'].upper(),r['kind']==r['spectral_type'].upper())
                             for r in records if r['tag']))
for t in ('sw106a','sw106b','sw061b'):
    rr = [r for r in tag.values() if r['Tag']==t]
    tt = [float(r['TsTo']) for r in rr]
    print(t,sorted({r['TagOnTime'] for r in rr}),min(tt),max(tt),
          'panel excerpts',Counter(tag[i]['REC'] for i in audit if i in tag and tag[i]['Tag']==t))
assert not any(r['tag_type'] for r in records)
assert all(r['spectral_type'].upper()==r['kind'] for r in records if r['tag'])
