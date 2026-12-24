"""J label audit using the pairlabels metadata and linkage rules."""
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import csv
import runpy
import sys
import tempfile

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
script = Path(sys.argv[2])
assert sha256(script.read_bytes()).hexdigest()=='5559afbc1fb501830d461698227368ab742446f2c71c48d9ac21d50d0f75fb31'
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp)/script.name
    path.write_bytes(script.read_bytes())
    g = runpy.run_path(str(path))
sys.path.insert(0,str(here))
import pulse_portability as pp
from shortlist import csv_rows, INPUT


def read(name,pin,key):
    rows = csv_rows(root,name,pin)
    data = {r[key]:r for r in rows}
    assert len(data)==len(rows)
    return data


def write(label,rows):
    with (here/f'id-pairjlabels-{label}.csv').open('w',newline='') as f:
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
import openpyxl
targets = {'5981','5987'}
late = set()
early = set()
five = defaultdict(list)
gaps = {}
raw = Counter()
for i,(d,n,t,u,w,length,v) in zip(s,g['rows'],strict=True):
    assert s[i]['IDN']==w
    if n!=5:
        continue
    five[d].append(i)
    gaps[i] = tuple(Decimal(s[i][f'ICI{k}']) for k in range(1,5))
    if (t,u)!=('1+1+3','J'):
        continue
    if 2014<=d.year<=2016 and w in targets:
        raw['rows']+=1
        raw['repeat']+=int(g['copies'][d,v]!=1)
    if g['copies'][d,v]!=1 or min(v)<=0 or length<=0:
        continue
    if d in g['catalog'][t,n,u][w]['early']:
        early.add(i)
    elif d in g['catalog'][t,n,u][w]['late']:
        late.add(i)
primary = {i for i in late if s[i]['IDN'] in targets}
assert len(primary)==67 and len(late)==104 and len({s[i]['IDN'] for i in early})==4
print('raw J target calls',raw,'early roster calls',len(early))
sys.argv = [sys.argv[0],str(root/'S19A/retagged.csv')]
pairs,_,_ = pp.load()
index = dict(enumerate(tag,2))
links = defaultdict(set)
wide = set()
for left,right in pairs:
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
clusters = {}
for i in late:
    nodes = {i}
    pending = [i]
    while pending:
        for j in links[pending.pop()]-nodes:
            nodes.add(j)
            pending.append(j)
    clusters[i] = frozenset(nodes)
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
                                         ['Duration','ICI1','ICI2','ICI3','ICI4']):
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


pix = root/'independentset/photo.xlsx'
assert sha256(pix.read_bytes()).hexdigest()=='10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f'
book = openpyxl.load_workbook(pix,read_only=True,data_only=True)
sheet = iter(book['Pix'].values)
hdr = next(sheet)
photos = defaultdict(set)
for row in sheet:
    r = dict(zip(hdr,row))
    if r['Class']!='M' and str(r['IDN']).isdigit() and int(r['IDN'])>0:
        photos[r['DateTime'].date()].add(str(r['IDN']))
book.close()
for label,ids in [('primary',primary),('other',late-primary)]:
    print(label,'metadata and views',sorted(Counter((classify(i),views(i)) for i in ids).items()))
    print(label,'ID / type',sorted(Counter((s[i]['IDN'],tag[i]['guy_coda_type'],
                        md.get(i,{}).get('codatype','')) for i in ids).items()))
    for field in ('Date','Tag','REC'):
        names = defaultdict(set)
        for i in ids:
            names[day(s[i]) if field=='Date' else tag[i][field]].add(s[i]['IDN'])
        print(label,field,'levels / pure',len(names),sum(len(v)==1 for v in names.values()))
    print(label,'linked clusters',len({clusters[i] for i in ids}))


def close(i,j):
    return i!=j and all(abs(x-y)<=Decimal('.002') for x,y in zip(gaps[i],gaps[j]))


groups = defaultdict(Counter)
for i in sorted(late):
    d,w = day(s[i]),s[i]['IDN']
    t = tag[i]
    near = [j for j in five[d] if close(i,j)]
    broad = [j for j in early if close(i,j)]
    peers = {j for j in near if j in tag}
    key = (d,w,t['Tag'])
    groups[key].update(calls=1,agree=classify(i)=='agree',timing=classify(i)=='timing',
        complementary=views(i)=='complement',double=views(i)=='double',unlinked=not links[i],
        disputed=i in wide,near=bool(near),same_tag=any(tag[j]['Tag']==t['Tag'] for j in peers),
        other_tag=any(tag[j]['Tag']!=t['Tag'] for j in peers),other_named=any(
        s[j]['IDN'] not in (w,'0','') for j in near),early_near=bool(broad),
        early_equal=any(gaps[i]==gaps[j] for j in broad),
        consistent=classify(i)=='agree' and i not in wide and views(i)!='double')
    if classify(i)!='agree':
        print('mismatch',d,w,classify(i),s[i]['nClicks'],t['nClicks'])
out = []
for (d,w,tagname),v in sorted(groups.items()):
    ids = {i for i in late if day(s[i])==d and s[i]['IDN']==w}
    out.append(dict(day=d,id=w,tag=tagname,rec=len({tag[i]['REC'] for i in ids}),
                    photo=int(w in photos[d]),other_photo=len((targets-{w})&photos[d]),
                    tags_on_day=len({r['Tag'] for r in tag.values() if day(r)==d}),**v))
write('days',out)
print('late counterpart tag, focal flag, local role, IDN, S01 IDN',
      sorted(Counter((tag[j]['Tag'],tag[j]['Focal'],tag[j]['Whale'],tag[j]['IDN'],
                      s.get(j,{}).get('IDN','absent')) for i in primary for j in links[i]).items()))
print('deployment names outside focal rows')
for label in sorted({tag[i]['Tag'] for i in primary}):
    dep = [r for r in tag.values() if r['Tag']==label]
    print(label,sorted({r['Name'] for r in dep}),sum(r['Focal']!='1.0' for r in dep))
print('primary day(gallery overlap)',len({day(s[i]) for i in early}&{day(s[i]) for i in primary}))
print('gallery days/calls by ID',sorted((w,len({day(s[i]) for i in early if s[i]['IDN']==w}),
    sum(s[i]['IDN']==w for i in early)) for w in {s[i]['IDN'] for i in early}))
