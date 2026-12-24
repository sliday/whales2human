"""Reclose identical gap subsets in both histories and both same-channel targets."""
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
    with (here/f'id-pairoverlap-{label}.csv').open('w',newline='') as f:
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


def project(v,keep):
    total = sum(v[k] for k in keep)
    return tuple(v[k]/total for k in keep)


def center(rows):
    return tuple(map(mean,zip(*rows)))


def credit(delta):
    return .5 if abs(delta)<=1e-12 else int(delta>0)


def score(a,b,d,x,y,keep,omit):
    vectors = []
    for w in (a,b):
        days = [center([project(r,keep) for r in v]) for t,v in history[w].items() if t<d and t!=omit]
        if not days:
            return None
        vectors.append(center(days))
    p,q = vectors
    z,h = project(x,keep),project(y,keep)
    dx = dist(z,q)**2-dist(z,p)**2
    dy = dist(h,p)**2-dist(h,q)**2
    delta = 2*sum((m-n)*(r-s) for m,n,r,s in zip(p,q,z,h))
    assert credit(dx+dy)==credit(delta)
    return credit(delta),(credit(dx)+credit(dy))/2


def connected(sets):
    clusters = []
    for items in sets:
        hits = [s for s in clusters if s&items]
        clusters = [s for s in clusters if not s&items]+[items.union(*hits)]
    return len(clusters)


def summarize(rows,omit):
    bycell = defaultdict(list)
    for r in rows:
        bycell[r['date'],r['pair']].append(r)
    byday = {d for d,p in bycell}
    names = [set(p.split('/')) for d,p in bycell]
    refs = [{(a,t) for a in p.split('/') for t in history[a] if t<d and t!=omit} for d,p in bycell]
    def macro(field):
        return mean(mean(mean(r[field] for r in group) for (d,p),group in bycell.items()
                         if d==date) for date in byday) if byday else ''
    return dict(components=len(rows),cells=len(bycell),days=len(byday),pairs=len({p for d,p in bycell}),
                name_blocks=connected(names),history_blocks=connected(refs),
                combined_blocks=connected([a|b|{d} for a,b,(d,p) in zip(names,refs,bycell)]),
                hits=sum(r['paired'] for r in rows),macro=macro('paired'),single=macro('single'))


omissions = sorted({t for _,d,a,b,*_ in trials for w in (a,b) for t in history[w] if t<d})
details,summary = [],[]
for omit in [None,*omissions]:
    for mode in ('full','masked'):
        rows = []
        for block,d,a,b,x,y,kept in trials:
            use = kept if mode=='masked' else range(4)
            result = score(a,b,d,x,y,use,omit) if len(use)>=2 else None
            if omit is None and mode=='full':
                assert result==(float(old[block]['shape']),float(old[block]['shape_single']))
            row = dict(omit=omit or 'none',mode=mode,block=block,date=d,pair='/'.join(sorted((a,b))),
                       touched=int(len(kept)<4),positions=' '.join(str(k+1) for k in use),
                       reason='too_few' if len(use)<2 else 'no_history' if result is None else 'scored',
                       paired=result[0] if result else '',single=result[1] if result else '')
            details.append(row)
            if result:
                rows.append(row)
        for label in ('all','touched','clear'):
            sub = [v for v in rows if label=='all' or v['touched']==(label=='touched')]
            summary.append(dict(omit=omit or 'none',mode=mode,panel=label,**summarize(sub,omit)))
write('decisions',details)
write('summary',summary)
