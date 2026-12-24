"""Expand same-channel rosters. Panel extraction adapted from pairoverlap 2a0dc5239."""
from collections import defaultdict
import csv
from hashlib import sha256
from itertools import combinations, product
from math import dist
from pathlib import Path
import runpy
from statistics import mean
import sys
import tempfile

import soundfile as sf

here = Path(__file__).resolve().parent
root,script,marksfile,reference = map(Path,sys.argv[1:])
sys.path.insert(0,str(here/'lead-runs'))
from chain import components,edges


def read(file):
    with file.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(label,rows):
    with (here/f'id-pairroster-{label}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


assert sha256(script.read_bytes()).hexdigest()=='5559afbc1fb501830d461698227368ab742446f2c71c48d9ac21d50d0f75fb31'
assert sha256(marksfile.read_bytes()).hexdigest()=='b549866f27807613b126f7af78eb258afbb83232ff4ac841ba0be1724c1f34da'
assert sha256(reference.read_bytes()).hexdigest()=='f2452e1bfe797a64fa2641e3b67558358a25201fd80a406a6b6e28a72771ea88'
with tempfile.TemporaryDirectory() as tmp:
    p = Path(tmp)/script.name
    p.write_bytes(script.read_bytes())
    g = runpy.run_path(str(p))
history = defaultdict(lambda:defaultdict(list))
values = {}
for i,(d,n,t,u,w,length,v) in enumerate(g['rows'],2):
    if (t,n,u)!=('1+1+3',5,'F') or length<=0 or min(v)<=0 or g['copies'][d,v]!=1:
        continue
    if d in g['catalog'][t,n,u].get(w,{}).get('early',{}):
        v = (tuple(x/sum(v) for x in v),(length,))
        history[w][d].append(v)
        values[i] = d,w,v
marks = defaultdict(set)
for r in read(marksfile):
    marks[int(r['clip'])].add(tuple(map(int,r['samples'].split('|'))))
loc = {int(r['clip']):int(r['line']) for r in read(here/'s07-join-audit/clip-rows.csv')}
seq = {int(r['clip']):r for r in read(here/'id-sequence.csv')}
pins = dict(reversed(s.split()) for s in (here/'lead-runs/more.sha256').read_text().splitlines())
files = {}
for c in range(1,363):
    name = f'S07/{c}.wav'
    path = root/name
    assert sha256(path.read_bytes()).hexdigest()==pins[name]
    files[c],fs = sf.read(path,dtype='int16',always_2d=True)
    assert fs==44100
adj = list(edges(files,44100))
direct = {frozenset((i,j)) for i,j,_ in adj}
old = {int(r['block']):r for r in read(reference)}
trials = []
for pos in components(files,adj):
    available = [c for c in pos if c in seq and loc[c] in values]
    for i,j in combinations(sorted(available,key=pos.get),2):
        d,a,x = values[loc[i]]
        day,b,y = values[loc[j]]
        assert d==day and seq[i]['label']==a and seq[j]['label']==b
        if a==b or not all(min(history[w])<d for w in (a,b)):
            continue
        block = min(pos)
        r = old[block]
        assert frozenset((i,j)) in direct and (d.isoformat(),a,b)==(r['day'],r['a'],r['b'])
        assert marks[i] and marks[j]
        collisions = set()
        for u,v in product(marks[i],marks[j]):
            assert len(u)==len(v)==5 and tuple(sorted(u))==u and tuple(sorted(v))==v
            for h,k in product(range(5),repeat=2):
                if abs((pos[i]+u[h])-(pos[j]+v[k]))<441:
                    collisions.add((h,k))
        assert bool(collisions)==(r['clear']=='0')
        removed = {g for hit in collisions for idx in hit for g in (idx-1,idx) if 0<=g<4}
        trials.append((block,d,a,b,x,y,tuple(sorted(set(range(4))-removed))))
assert len(trials)==len(old)==12


def center(rows):
    return tuple(map(mean,zip(*rows)))


def choices(templates,queries,rule,gate):
    costs = [{k:dist(x,v) for k,v in templates.items()} for x in queries]
    nearest = [[k for k,v in c.items() if v<=min(c.values())+1e-12] for c in costs]
    if rule=='separate':
        winners = list(product(*nearest))
    else:
        p = 2 if rule=='squared' else 1
        sums = {(i,j):costs[0][i]**p+costs[1][j]**p
                for i,j in product(templates,repeat=2) if i!=j}
        best = min(sums.values())
        winners = [ij for ij,cost in sums.items() if cost<=best+1e-12]
    if not gate:
        return winners
    radii = {k:min(dist(v,w) for j,w in templates.items() if j!=k)/2
             for k,v in templates.items()}
    return [tuple(k if nearest[i]==[k] and costs[i][k]<radii[k] else ''
                  for i,k in enumerate(names)) for names in winners]


def outcomes(names,a,b):
    right = (names[0]==a)+(names[1]==b)
    issued = sum(map(bool,names))
    return dict(right=right,wrong=issued-right,withheld=2-issued,
                outside=sum(bool(n) and n not in (a,b) for n in names),
                repeated=int(issued==2 and names[0]==names[1]),
                both=int(right==2),neither=int(right==0),complete=int(issued==2))


records = []
groups = defaultdict(list)
for block,d,a,b,x,y,keep in trials:
    for idx,method in enumerate(('shape','duration')):
        gallery = {w:center([center([v[idx] for v in group]) for t,group in dates.items() if t<d])
                   for w,dates in history.items() if min(dates)<d}
        assert {a,b}<=gallery.keys()
        for scope in ('all','oracle'):
            templates = gallery if scope=='all' else {k:gallery[k] for k in (a,b)}
            for rule,gate in product(('separate','distance','squared'),(0,1)):
                winners = choices(templates,(x[idx],y[idx]),rule,gate)
                scored = [outcomes(p,a,b) for p in winners]
                measures = {k:mean(v[k] for v in scored) for k in scored[0]}
                if scope=='oracle' and not gate:
                    if rule=='squared':
                        assert measures['both']==float(old[block][method])
                    if rule=='separate':
                        assert measures['right']==2*float(old[block][method+'_single'])
                row = dict(day=d,block=block,clear=int(len(keep)==4),truth=a+'/'+b,method=method,
                           scope=scope,roster='/'.join(sorted(templates)),rule=rule,gate=gate,
                           assignments=len(winners),pred=' '.join('/'.join(n or '-' for n in p)
                                                                  for p in winners),**measures)
                records.append(row)
                for panel in (['all','clear'] if len(keep)==4 else ['all']):
                    groups[panel,scope,method,rule,gate].append(row)
write('decisions',records)
out = []
for (panel,scope,method,rule,gate),group in sorted(groups.items()):
    days = sorted({r['day'] for r in group})
    for day in ['all',*days]:
        sub = [v for v in group if day=='all' or v['day']==day]
        dates = sorted({r['day'] for r in sub})
        row = dict(panel=panel,scope=scope,method=method,rule=rule,gate=gate,day=day,
                   dates=len(dates),pairs=len(sub),ties=sum(v['assignments']>1 for v in sub))
        row.update({k:sum(r[k] for r in sub) for k in measures})
        assert row['right']+row['wrong']+row['withheld']==2*len(sub)
        for k in ('both','right'):
            row['macro_'+k] = mean(mean(r[k] for r in sub if r['day']==t) for t in dates)/(1 if k=='both' else 2)
        out.append(row)
write('summary',out)
