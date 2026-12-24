"""Cross-name window audit for fixed #2144 catalogue assignments."""
from collections import defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import mean
import csv
import sys
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here/'s07-join-audit'))
from common import read_pcm


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-audiotagbias-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


root = Path(sys.argv[1])
meta = {int(r['clip']):r for r in read(root/'id-audioindependence-components.csv',
            '9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')}
anchors = read(here/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
events = read(here/'id-sharedmarks-pairs.csv','0a68a7b31dab402235d0b0d24d20f67f9a173a99c669cc308476427b3e85eeb4')
pool = read(Path(sys.argv[2]),'73d1a3b5374f1bcb9c1d6b035a4a573fa6cdc4498fc01f3225c4f9bdda486036')
paths = {i:root/f'S07/{i}.wav' for i in range(1,363)}
assert sha256(b''.join(sha256(p.read_bytes()).digest() for p in paths.values())).hexdigest()=='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3'
lags = np.arange(89,221)
bins = np.flatnonzero(np.diff(lags*10000//44100,prepend=-1))
curves,db,pcm,clock = {},{},{},{}
marks = defaultdict(list)
for i in meta:
    x = read_pcm(str(paths[i]))[0][:,0]
    for r in anchors:
        if int(r['clip'])!=i:
            continue
        k = (i,int(r['mark']))
        t = int(r['local'])
        marks[i].append(k)
        clock[k] = (r['component'],t+int(r['offset']))
        v = x[t-88:t+353]
        assert len(v)==441 and min(v)<max(v)
        pcm[k] = v.tobytes()
        u = v.astype(float)-v.mean()
        c = np.correlate(u,u,'full')[440:]
        curves[k],db[k] = abs(c[lags])/c[0],10*np.log10(c[0]/441)
collisions = set()
mask = dict(original=set(),exact=set(),overlap=set())
for a,b in combinations(clock,2):
    if meta[a[0]]['label']==meta[b[0]]['label']:
        continue
    exact = pcm[a]==pcm[b]
    partial = clock[a][0]==clock[b][0] and 0<abs(clock[a][1]-clock[b][1])<441
    if exact or partial:
        collisions.add(frozenset((a,b)))
        mask['overlap'].update((a,b))
        if exact:
            mask['exact'].update((a,b))
assert collisions=={frozenset((int(r['clip'+j]),int(r['mark'+j])) for j in ('1','2'))
                    for r in events if r['different']=='1' and (r['exact']=='1' or r['partial']=='1')}
values = {}
for key,removed in mask.items():
    for i,keys in marks.items():
        keep = [k for k in keys if k not in removed]
        if len(keep)<4:
            continue
        v = np.maximum.reduceat(np.mean([curves[k] for k in keep],axis=0),bins)
        values[key,i] = v/np.linalg.norm(v),mean(db[k] for k in keep),len(keep)


def assign(t,key='original'):
    (q,h,_),(p,g,_),(a,u,_),(b,v,_) = [values[key,i] for i in t]
    def credit(delta):
        return .5 if abs(delta)<=1e-12 else int(delta>0)
    return credit((q-p)@(a-b)),credit(abs(h-v)+abs(g-u)-abs(h-u)-abs(g-v))


def average(rows,k,cols=('dates','names','blocks')):
    if not rows:
        return ''
    if not cols:
        return mean(r[k] for r in rows)
    groups = defaultdict(list)
    for r in rows:
        groups[r[cols[0]]].append(r)
    return mean(average(g,k,cols[1:]) for g in groups.values())


slots = ('q','p','a','b')
clips = sorted({int(r[k]) for k in slots for r in pool})
inventory,alts = [],defaultdict(list)
for i in clips:
    for j in marks:
        if meta[i]['component']!=meta[j]['component'] or meta[i]['label']==meta[j]['label']:
            continue
        if ('original',j) not in values or min(np.diff([clock[k][1] for k in marks[j]]))<486:
            continue
        if not any(frozenset((a,b)) in collisions for a in marks[i] for b in marks[j]):
            alts[i].append(j)
    inventory.append(dict(clip=i,component=meta[i]['component'],mixed=meta[i]['mixed'],marks=len(marks[i]),
                       exact=len(set(marks[i])&mask['exact']),overlap=len(set(marks[i])&mask['overlap']),
                       alternatives=' '.join(map(str,alts[i]))))
write('clips',inventory)
rows,swaps = [],[]
for idx,r in enumerate(pool,2):
    t = tuple(int(r[k]) for k in slots)
    profile,level = assign(t)
    assert profile==float(r['profile']) and level==float(r['level'])
    base = dict(line=idx,dates=r['dates'],names=r['names'],blocks=r['blocks'],packed=int(r['packed']),
                original=profile,original_level=level)
    def add(panel,score):
        rows.append(dict(**base,panel=panel,profile=score[0],level=score[1]))
    add('original',(profile,level))
    if not any(int(meta[i]['mixed']) for i in t):
        add('unmixed',(profile,level))
    for key in ('exact','overlap'):
        affected = any(k in mask[key] for i in t for k in marks[i])
        if not affected:
            add(key+'_drop',(profile,level))
            if key=='overlap':
                scores = [profile]
                for pos,i in enumerate(t):
                    for j in alts[i]:
                        scores.append(assign(t[:pos]+(j,)+t[pos+1:])[0])
                swaps.append(dict(**base,alternatives=len(scores)-1,low=min(scores),high=max(scores),
                                  flip=int(min(scores)<max(scores))))
        if all((key,i) in values for i in t):
            result = assign(t,key)
            add(key+'_mask',result)
            if affected:
                add(key+'_affected',result)
            if len({values[key,i][2] for i in t})==1:
                add(key+'_equal',result)
write('decisions',rows)
if swaps:
    write('swaps',swaps)
    print(len(swaps),[(k,average(swaps,k)) for k in ('original','low','high','flip')])
panels = ['original','unmixed']+[k+'_'+v for k in ('exact','overlap') for v in ('drop','mask','affected','equal')]
summary = []
for packed in (0,1):
    for panel in panels:
        group = [r for r in rows if r['panel']==panel and r['packed']>=packed]
        cuts = [('all','')]+[(key,v) for key in ('dates','names')
                            for v in sorted({v for r in pool for v in r[key].split()})]
        for key,v in cuts:
            sub = [r for r in group if key=='all' or v not in r[key].split()]
            rec = dict(packed=packed,panel=panel,omit=key,value=v,n=len(sub),
                       clips=len({pool[r['line']-2][s] for r in sub for s in slots}),
                       dates=len({r['dates'] for r in sub}),cells=len({(r['dates'],r['names']) for r in sub}),
                       changes=sum(r['original']!=r['profile'] for r in sub),
                       wins=sum(r['profile'] for r in sub))
            for k in ('original','original_level','profile','level'):
                rec[k] = average(sub,k,() if packed else ('dates','names','blocks'))
            summary.append(rec)
write('summary',summary)
