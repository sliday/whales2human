"""Single views, uncertain credits and independent within-role rotations."""
from collections import Counter,defaultdict
import csv
from decimal import Decimal as D
from itertools import combinations,product
from pathlib import Path
from runpy import run_path
import sys
import numpy as np

core = run_path(str(Path(__file__).with_name('run.py')))
root = Path(sys.argv[1])
data = core['inputs'](root)
by = defaultdict(list)
for k,v in data['S19A'].items():
    for _,i,g,role,_ in v:
        if core['symbol'](g,'main') is not None:
            by[k[0],len(g)].append((k[1],i,g,role))
bad,duplicate = set(),set()
for group in by.values():
    for (tag,i,g,x),(other,j,h,y) in combinations(group,2):
        if tag!=other and all(abs(a-b)<D('.002') for a,b in zip(g,h)):
            duplicate.update((i,j))
            if x==y==1:
                bad.update((i,j))
print('cross-tag,disputed',len(duplicate),len(bad))
with (root/'roles.csv').open() as f:
    extra = {(r['Tag'],r['REC']) for r in csv.DictReader(f) if int(r['Whale'])>2}


def single(panel,choose,screen):
    tags = defaultdict(set)
    for d,name,*_ in data[panel]:
        tags[d].add(name.split('_')[0])
    blocks = {}
    for k,v in data[panel].items():
        if k[1].split('_')[0]!=choose(tags[k[0]]):
            continue
        if screen and k[1] in ('sw140b_Coda_27','sw143a_Coda_8'):
            continue
        blocks[k] = [(t,i,[] if screen and panel=='S19A' and i in bad else g,r,a)
                     for t,i,g,r,a in v]
    return blocks


def rotations(s,roles):
    masks = [r==roles[0] for r in roles]
    a,b = [[v for v,x in zip(s,masks) if x==flag] for flag in (True,False)]
    for i,j in product(range(len(a)),range(max(len(b),1))):
        left,right = iter(a[i:]+a[:i]),iter(b[j:]+b[:j])
        yield [next(left if x else right) for x in masks]


def rival(blocks,label):
    dist = [np.ones(1),np.ones(1)]
    obs = np.zeros(2,int)
    den = np.zeros(2,int)
    summary = defaultdict(lambda:np.zeros(4))
    for k,v in sorted(blocks.items()):
        role = {i:r for t,i,g,r,a in v}
        for group in core['pieces'](v,'main',Counter()):
            for i in range(0,len(group),24):
                chunk = group[i:i+24]
                if len(chunk)<4:
                    continue
                s,ids = zip(*chunk)
                roles = tuple(role[j] for j in ids)
                masks = [[True]*(len(s)-3),
                         [core['hit'](*roles[u:u+4],'pair') for u in range(len(s)-3)]]
                hits = [[core['hit'](*seq[u:u+4],'pair') for u in range(len(s)-3)]
                        for seq in rotations(s,roles)]
                counts = np.array(hits,int)@np.array(masks,int).T
                den += np.sum(masks,axis=1)
                obs += counts[0]
                summary[k[0]] += np.r_[counts[0],counts.mean(0)]
                for j in (0,1):
                    dist[j] = np.convolve(dist[j],np.bincount(counts[:,j])/len(counts))
    for d,stats in sorted(summary.items()):
        print('schedule-day',label,d,*stats)
    for j,p in enumerate(dist):
        print('schedule',label,j,den[j],obs[j],p@np.arange(len(p)),sum(p[obs[j]:]))


for panel in ('S19A','S04'):
    for view in (min,max):
        for screen in (False,True):
            blocks = single(panel,view,screen)
            label = panel+'-'+view.__name__+('-clean' if screen else '-all')
            for event in ('cycle','pair','fixed'):
                name = label+'-'+event
                core['analyze'](blocks,'main',name,event=event,detail=True)
                if screen:
                    for mode in ('role1','role2','split','short','trim','counts'):
                        core['analyze'](blocks,mode,name,event=event)
                    for animal in sorted({x[4] for v in blocks.values() for x in v if x[4]}):
                        core['analyze'](blocks,'main',name,drop=animal,event=event)
            if screen:
                rival(blocks,label)
                if panel=='S19A':
                    rival({k:v for k,v in blocks.items() if k[1:3] not in extra},label+'-two')
