"""Same-receiver checks for earlier known S01 pairs."""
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
    with (here/f'id-pairday-{label}.csv').open('w',newline='') as f:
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
from itertools import product
from math import dist
from statistics import mean
import soundfile as sf

sys.path.insert(0,str(here/'lead-runs'))
from chain import edges,components


def day(r):
    return datetime.strptime(r['Date'].replace('מרץ','03').replace('מאי','05').replace('/','-'),'%d-%m-%Y').date()


def agree(i):
    if i not in tag or i not in md:
        return False
    a,b = s[i],tag[i]
    n = int(a['nClicks'])
    return (b['Focal']=='1.0' and b['Whale']=='1' and b['IDN']==a['IDN']!='9999'
            and b['Unit']==a['Unit'] and day(a)==day(b) and a['nClicks']==b['nClicks']
            and md[i]['focal']=='True' and b['Name']==md[i]['whale'] not in ('','UNID')
            and abs(float(md[i]['Duration'])-float(b['Duration']))<=.001
            and all(abs(float(a[f])-float(b[f]))<=.001 for f in
                    ['Duration']+[f'ICI{k}' for k in range(1,n)]))


sets = Path(sys.argv[3])
marks = defaultdict(set)
for r in csv_rows(sets.parent,sets.name,'b549866f27807613b126f7af78eb258afbb83232ff4ac841ba0be1724c1f34da'):
    marks[int(r['clip'])].update(map(int,r['samples'].split('|')))
sys.argv = [sys.argv[0],str(root/'S19A/retagged.csv')]
pairs,_,_ = pp.load()
index = dict(enumerate(tag,2))
links = defaultdict(set)
for left,right in pairs:
    for x,y in pp.linked(left,right)[1]:
        i,j = index[x.line],index[y.line]
        links[i].add(j)
        links[j].add(i)
assert sum(map(len,links.values()))==610
history = defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
late = defaultdict(lambda:defaultdict(list))
values = {}
for i,(d,n,t,u,w,length,v) in zip(s,g['rows'],strict=True):
    key = t,n,u
    if w not in g['catalog'][key] or length<=0 or not v or min(v)<=0 or g['copies'][d,v]!=1:
        continue
    rec = g['catalog'][key][w]
    if d in rec['early']:
        values[i] = d,key,w,(tuple(x/sum(v) for x in v),(length,))
        history[key][w][d].append(values[i][-1])
    elif d in rec['late'] and rec['early']:
        late[d,key][w].append(i)
assert sum(len(ids) for cell in late.values() for ids in cell.values())==347


def views(group,field,project=False):
    own = {tag[i][field] for i in group}
    if project:
        own |= {tag[j][field] for i in group for j in links[i] if tag[j]['Focal']=='0.0'}
    return own


rows = []
for (d,(t,n,u)),cell in sorted(late.items()):
    for a,b in combinations(sorted(cell),2):
        A,B = [[i for i in cell[w] if agree(i)] for w in (a,b)]
        z = dict(day=d,unit=u,kind=t,n=n,a=a,b=b,left=len(cell[a]),right=len(cell[b]),
                 left_named=len(A),right_named=len(B))
        for field in ('Tag','REC'):
            for proj in (False,True):
                z[field+('_projected' if proj else '')] = len(views(A,field,proj)&views(B,field,proj))
        rows.append(z)
write('late',rows)
print('direct and projected',len(rows),sum(r['REC'] for r in rows),sum(r['REC_projected'] for r in rows))
assert not any(r['Tag'] or r['REC'] for r in rows)
print('nonzero S19A ids per tag and REC')
for f in ('Tag','REC'):
    ids = defaultdict(set)
    for r in tag.values():
        if r['IDN'] not in ('','0','9999'):
            ids[r[f]].add(r['IDN'])
    print(f,len(ids),max(map(len,ids.values())))

pins = dict(reversed(s.split()) for s in (here/'lead-runs/more.sha256').read_text().splitlines())
locator = {int(r['clip']):list(s)[int(r['line'])-2] for r in
           csv.DictReader((here/'s07-join-audit/clip-rows.csv').open())}
sequence = {}
for r in csv.DictReader((here/'id-sequence.csv').open()):
    c = int(r['clip'])
    i = locator[c]
    assert s[i]['IDN']==r['label'] and day(s[i]).isoformat()==r['date']
    sequence[c] = i
assert len(sequence)==244
funnel = Counter()
out = []


def template(key,w,d,j):
    center = lambda vs: tuple(map(mean,zip(*vs)))
    return center([center([v[j] for v in group]) for date,group in history[key][w].items() if date<d])


def credit(delta):
    return .5 if abs(delta)<=1e-12 else int(delta>0)


for fs,clips in [(44100,range(1,363)),(96000,range(777,817))]:
    files = {}
    for c in clips:
        name = f'S07/{c}.wav'
        p = root/name
        assert sha256(p.read_bytes()).hexdigest()==pins[name]
        files[c],rate = sf.read(p,dtype='int16',always_2d=True)
        assert rate==fs
    direct = list(edges(files,fs))
    adjacent = {frozenset((i,j)) for i,j,_ in direct}
    for pos in components(files,direct):
        candidates = sorted((c for c in pos if c in sequence and sequence[c] in values),key=pos.get)
        for i,j in combinations(candidates,2):
            d,key,a,x = values[sequence[i]]
            e,key2,b,y = values[sequence[j]]
            assert d==e
            if key!=key2 or a==b:
                continue
            funnel['same component and stratum']+=1
            if not all(any(t<d for t in history[key][w]) for w in (a,b)):
                continue
            funnel['both known']+=1
            disjoint = int(pos[i]+len(files[i])-.475*fs<pos[j]+.475*fs)
            funnel['separate spans']+=disjoint
            assert fs==44100 and marks[i] and marks[j]
            gap = min(abs((pos[i]+x)-(pos[j]+y)) for x,y in product(marks[i],marks[j]))
            t,n,u = key
            row = dict(day=d,unit=u,kind=t,n=n,a=a,b=b,block=min(pos),disjoint=disjoint,separation=gap,clear=int(gap>=441),
                       direct=int(frozenset((i,j)) in adjacent))
            for idx,method in enumerate(('shape','duration')):
                A,B = [template(key,w,d,idx) for w in (a,b)]
                dx = dist(x[idx],B)**2-dist(x[idx],A)**2
                dy = dist(y[idx],A)**2-dist(y[idx],B)**2
                dot = sum((p-q)*(r-s) for p,q,r,s in zip(A,B,x[idx],y[idx]))
                assert credit(2*dot)==credit(dx+dy)
                row[method] = credit(dx+dy)
                row[method+'_single'] = (credit(dx)+credit(dy))/2
            out.append(row)
print('historical channel',dict(funnel))
if out:
    write('historical',out)

for panel in ('all','clear','disjoint'):
    sub = [v for v in out if panel=='all' or v[panel]]
    days = sorted({v['day'] for v in sub})
    print(panel,len(sub),len(days),len({v['block'] for v in sub}))
    if sub:
        for field in ('shape','duration','shape_single','duration_single'):
            print(field,sum(r[field] for r in sub),mean(mean(r[field] for r in sub if r['day']==d) for d in days))
