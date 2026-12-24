"""Can matched clips supply third-label comparisons on replicated dates?"""
from collections import defaultdict
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import csv
import sys
import numpy as np
from scipy.optimize import milp,Bounds,LinearConstraint

here = Path(__file__).resolve().parent


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-audioabsent-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


dc = read(Path(sys.argv[1])/'S01/DominicaCodas.csv','53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45')
source = read(Path(sys.argv[2]),'0577b6c6125720a7870f119520cc6578798a120e04d190298ebc6c2a0d6008fd')
screen = read(Path(sys.argv[3]),'ceda78799c10096e0b46d2cd72505e86df4b8a5ae3fc52bf4485824325e4a427')
meta = {r['clip']:r for r in read(Path(sys.argv[4]),'9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')}
events = read(here/'id-sharedmarks-pairs.csv','0a68a7b31dab402235d0b0d24d20f67f9a173a99c669cc308476427b3e85eeb4')
clean = {r['clip'] for r in screen if r['keep']=='1'}
cross = {e[k] for e in events if e['different']=='1' and (e['exact']=='1' or e['partial']=='1')
         for k in ('clip1','clip2')}
unmixed = {i for i in meta if meta[i]['mixed']=='0'}-cross
day,name,block,dur,count,kind = ({} for _ in range(6))
marks = defaultdict(list)
for r in read(here/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69'):
    marks[r['clip']].append(int(r['local']))
for i,m in meta.items():
    r = dc[int(m['line'])-2]
    day[i],name[i],block[i] = m['day'],m['label'],m['component']
    assert name[i]==r['IDN']
    dur[i],count[i],kind[i] = Decimal(r['Duration']),int(r['nClicks']),r['CodaType']
good = {i for i,t in marks.items() if len(t)>=4 and min(np.diff(t))>=486}
triples = [(r['query'],r['same'],r['rival']) for r in source]
triples = [t for t in triples if set(t)<=clean]
assert len(triples)==2656 and sum(set(t)<=unmixed for t in triples)==109
for q,a,b in triples:
    assert name[q]==name[a]!=name[b] and day[a]==day[b]<day[q]
pool = [(q,a,b,u) for q,a,b in triples for u in meta if day[u]==day[q] and name[u] not in (name[a],name[b])]
stages = []


def describe(rows):
    return dict(n=len(rows),pairs=len({tuple(sorted(t[1:3])) for t in rows}),
                members=len({t[0] for t in rows}),outsiders=len({t[3] for t in rows}),
                outsider_labels=' '.join(sorted({name[t[3]] for t in rows})),
                earlier=' '.join(sorted({day[t[1]] for t in rows})),
                later=' '.join(sorted({day[t[0]] for t in rows})),
                clips=len({i for t in rows for i in t}),components=len({block[i] for t in rows for i in t}))


panels = {}
for key,f in [('third',lambda t:True),('screen',lambda t:set(t)<=clean),
              ('separated',lambda t:set(t)<=good),
              ('rhythm',lambda t:len({kind[i] for i in t})==1),
              ('annotated',lambda t:len({count[i] for i in t})==1),
              ('detected',lambda t:len({len(marks[i]) for i in t})==1),
              ('components',lambda t:len({block[i] for i in t})==4),
              ('duration',lambda t:max(dur[i] for i in t)<=Decimal('1.10')*min(dur[i] for i in t)),
              ('unmixed',lambda t:set(t)<=unmixed)]:
    pool = [t for t in pool if f(t)]
    if key in ('duration','unmixed'):
        panels[key] = pool
    for d in ['all']+sorted({day[q] for q,a,b in triples}):
        stages.append(dict(step=key,query_day=d,**describe([t for t in pool if d=='all' or day[t[0]]==d])))
write('support',stages)


def capacity(rows,unique):
    if not rows:
        return 0
    cells = [{block[i] for i in t} | ({day[t[0]]} if unique else set()) for t in rows]
    mat = np.array([[int(k in group) for group in cells] for k in sorted(set.union(*cells))])
    fit = milp(-np.ones(len(rows)),bounds=Bounds(0,1),integrality=1,
               constraints=LinearConstraint(mat,0,1),options={'mip_rel_gap':0})
    assert fit.success and fit.mip_gap<1e-10 and np.all(mat@np.rint(fit.x)<=1)
    return int(round(-fit.fun))


summary = []
for key,rows in panels.items():
    for field,v in [('all','')]+[(k,v) for k in ('day','label')
                                for v in sorted({meta[i][k] for t in triples for i in t})]:
        eligible = [t for t in rows if not v or all(meta[i][field]!=v for i in t)]
        summary.append(dict(panel=key,omit=field,value=v,**describe(eligible),
                            disjoint=capacity(eligible,False),distinct_days=capacity(eligible,True)))
write('capacity',summary)

from statistics import mean
sys.path.insert(0,str(here/'s07-join-audit'))
from common import read_pcm
features = read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')
paths = {str(i):Path(sys.argv[1])/f'S07/{i}.wav' for i in range(1,363)}
assert sha256(b''.join(sha256(p.read_bytes()).digest() for p in paths.values())).hexdigest()=='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3'
profile,level = {},{}
for r in features:
    i = r['clip']
    vec = np.array([float(r[f'x{j}']) for j in range(9,39)])
    profile[i] = vec/np.linalg.norm(vec)
    x = read_pcm(str(paths[i]))[0][:,0].astype(float)
    db = []
    for t in marks[i]:
        v = x[t-88:t+353]
        assert len(v)==441
        db.append(10*np.log10(np.mean((v-v.mean())**2)))
    level[i] = mean(db)


def scores(i,a,b):
    ca,cb = profile[i]@profile[a],profile[i]@profile[b]
    return (max(ca,cb),-min(abs(level[i]-level[a]),abs(level[i]-level[b])),
            abs(ca-cb),a if ca>cb+1e-12 else b if cb>ca+1e-12 else '')


def credit(a,b):
    return .5 if abs(a-b)<=1e-12 else int(a>b)


def balanced(group,k):
    cells = defaultdict(lambda:defaultdict(list))
    for r in group:
        cells[r['day']][r['pair']].append(r[k])
    return mean(mean(mean(v) for v in m.values()) for m in cells.values()) if group else ''


data,results = [],[]
for key,rows in panels.items():
    if next(r['distinct_days'] for r in summary if r['panel']==key and r['omit']=='all')<2:
        continue
    batch = []
    for q,a,b,u in rows:
        x,y = scores(q,a,b),scores(u,a,b)
        assert abs(level[q]-level[a])!=abs(level[q]-level[b])
        rec = dict(panel=key,day=day[q],earlier=day[a],pair=' '.join(sorted([a,b])),
                   query=q,outsider=u,member=name[q],absent=name[u],rival=name[b],
                   same=int(bool(x[3]) and x[3]==y[3]))
        for j,k in enumerate(('profile','level','gap')):
            rec[k] = credit(x[j],y[j])
            rec[k+'_difference'] = x[j]-y[j]
        rec['both_fail'] = int(rec['gap']==0 and rec['level']==0)
        batch.append(rec)
    data.extend(batch)
    cuts = [(r['omit'],r['value']) for r in summary if r['panel']==key]
    cuts.extend(('query_day',d) for d in sorted({r['day'] for r in batch}))
    for field,v in cuts:
        eligible = [r for r in batch if not v or (field=='query_day' and v==r['day'])
                    or (field=='day' and v not in (r['day'],r['earlier']))
                    or (field=='label' and v not in (r['member'],r['rival'],r['absent']))]
        for mode in ('all','same','both_fail'):
            sub = [r for r in eligible if mode=='all' or r[mode]]
            result = dict(panel=key,omit=field,value=v,mode=mode,n=len(sub),
                          days=len({r['day'] for r in sub}),pairs=len({r['pair'] for r in sub}))
            for k in ('profile','level','gap'):
                result[k] = balanced(sub,k)
            results.append(result)
write('comparisons',data)
write('summary',results)
