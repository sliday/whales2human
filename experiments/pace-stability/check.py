"""Independent decimal CSV enumeration. No scorer imports."""
from collections import Counter, defaultdict
import csv
from datetime import datetime
from decimal import Decimal as D
from itertools import combinations, permutations
from math import isclose
from pathlib import Path
from statistics import median
import sys

root,output = map(Path,sys.argv[1:])
expected = {}
raw = []
with (root/'DominicaCodas.csv').open(encoding='utf-8-sig') as stream:
    for i,r in enumerate(csv.DictReader(stream),2):
        r["line"] = i
        day = datetime.strptime(r['Date'].replace('-','/'),'%d/%m/%Y').date().isoformat()
        if day[:4]>'2010':
            continue
        n = int(r['nClicks'])
        gaps = tuple(D(r[f'ICI{i}']) for i in range(1,n))
        raw.append((day,gaps,r))
freq = Counter((d,g) for d,g,r in raw)
panels = defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
catalog = []
for day,g,r in raw:
    unit,name,kind = r['Unit'],r['IDN'],r['CodaType']
    if (len(name)==4 and name.isdigit() and 0<int(name)<9999 and len(unit)==1
            and unit.isalpha() and kind and 'NOISE' not in kind and 2<=len(g)<=9
            and min(g)>0 and D(r['Duration'])>0 and freq[day,g]==1):
        panels[unit,kind,str(len(g)+1)][day][name].append(round(sum(g)*10**7/len(g)))
        catalog.append((r["line"],day,name,unit,kind,tuple(map(float,g)),None))

from datetime import date
from math import log
import numpy as np


def match(key,scores):
    assert key in expected,key
    vals = expected.pop(key)
    assert len(vals)==len(scores) and np.allclose(scores,vals,rtol=0,atol=1e-9),(key,scores,vals)


partition = 'odd'
for line in output.read_text().splitlines():
    f = line.split()
    if f[0] in ('trio','id','clock'):
        k = {'trio':8,'id':4,'clock':7}[f[0]]
        # Each trio is printed once per partition.
        name = tuple(f[:k])
        if f[0]=='trio':
            name = (partition,)+name
        assert name not in expected
        expected[name] = list(map(float,f[k:]))
    elif f[0]=='odd':
        partition = 'half'
print('to verify',Counter(k[:2] if k[0] in ('clock','id') else k[0] for k in expected))


def credit(a,b):
    return (a<b)+.5*(a==b)


for (unit,kind,n),calendar in panels.items():
    for day,g in calendar.items():
        for mode in ('odd','half'):
            parts = {}
            for name,x in g.items():
                if len(x)<2:
                    continue
                cut = len(x)//2
                parts[name] = ((median(x[::2]),median(x[1::2])) if mode=='odd'
                               else (median(x[:cut]),median(x[cut:])))
            for i,j,k in permutations(parts,3):
                (a,x),(b,y),(c,z) = (parts[t] for t in (i,j,k))
                if not a<b<c:
                    continue
                pos = [int(v==goal and [x,y,z].count(v)==1)
                       for v,goal in zip((x,y,z), sorted((x,y,z)))]
                u,v,w = pos
                match((mode,'trio',day,unit,kind,n,i,j,k),
                      [credit(x,z),*pos,(u+w)/2-v,(credit(x,y)+credit(y,z))/2])
        for i,v in g.items():
            def row(d):
                return '_'.join((d,unit,kind,n,i))
            refs = {}
            for d,h in sorted(calendar.items()):
                delta = (date.fromisoformat(day)-date.fromisoformat(d)).days
                if delta>=2 and i in h:
                    refs[0 if delta<=30 else 1 if delta<=365 else 2] = d
            if 0 in refs:
                for binno in set(refs)-{0}:
                    ds = (refs[0],refs[binno])
                    match(('clock','days',str(binno),day,row(day),*map(row,ds)),
                          [abs(log(median(v)/median(calendar[d][i]))) for d in ds])


def read(path):
    with path.open(encoding='utf-8-sig') as stream:
        return list(csv.DictReader(stream))


ctx = read(Path(__file__).resolve().parents[1]/'galapagos-ocean/extensions/dominica/retag_context.csv')
tagged = []
timed = defaultdict(list)
for i,(r,d) in enumerate(zip(read(root/'roles.csv'),ctx),2):
    if not (r['Focal'].startswith('1') and r['Whale']=='1' and d['motion']=='ok'
            and d['dual_credit']=='0' and d['depth_m']):
        continue
    unit,name,kind,n = r['Unit'],r['IDN'],r['guy_coda_type'],int(r['nClicks'])
    if not (name.isdigit() and len(name)==4 and 0<int(name)<9999 and len(unit)==1
            and unit.isalpha() and kind and 'NOISE' not in kind and 3<=n<=41):
        continue
    gaps = [D(r[f'ICI{k}']) for k in range(1,n)]
    if min(gaps)<=0:
        continue
    day = datetime.strptime(r['Date'].replace('מרץ','03').replace('מאי','05'),'%d-%m-%Y').date().isoformat()
    band = sum(D(d['depth_m'])>=m for m in (20,40))
    tagged.append((i,day,name,unit,kind,tuple(map(float,gaps)),band))
    timed[r['Tag']].append((D(r['TsTo']),i,(name,kind,n),sum(gaps),day))
for seq in timed.values():
    cap = Counter()
    for t,i,key,z,day in sorted(seq):
        ref = {}
        for u,j,k,w,_ in sorted(seq,reverse=True):
            if k==key and u+w<t:
                lag = t-u
                ref.setdefault(0 if lag<60 else 1 if lag<600 else 2 if lag<3600 else 3,(j,w))
        if 0 in ref:
            for j in set(ref)-{0}:
                cap[j]+=1
                if cap[j]<=10:
                    a,b = ref[0],ref[j]
                    match(('clock','seconds',str(j),day,str(i),str(a[0]),str(b[0])),
                          [abs(log(z/a[1])),abs(log(z/b[1]))])

# Build day-level templates first, averaging log gaps with NumPy.
for panel,source in [('catalog',catalog),('depth',tagged)]:
    vectors = {}
    for idx,d,i,u,k,g,b in source:
        vectors[idx] = np.log(g)
    for day in sorted({r[1] for r in source}):
        available = [r for r in source if abs((date.fromisoformat(day)-
                     date.fromisoformat(r[1])).days)>(panel=='depth')]
        for idx,d,name,unit,kind,gaps,depth in source:
            if d!=day:
                continue
            same_n = [r for r in available if len(r[5])==len(gaps)]
            same_t = [r for r in same_n if r[4]==kind]
            if panel=='catalog':
                same_u = [r for r in same_t if r[3]==unit]
                present = {r[2] for r in source if r[1]==day and r[3]==unit}
                eligible = {r[2] for r in same_u}
                groups = [same_n,same_t,same_u,[r for r in same_u if r[2] in present]]
                flag = len(eligible & present)==1
            else:
                same_d = [r for r in same_t if r[-1]==depth]
                eligible = {r[2] for r in same_d}
                groups = [[r for r in same_t if r[2] in eligible],same_d]
                flag = len({r[2] for r in same_d if r[3]==unit})>=2
            if len(eligible)<2 or name not in eligible:
                continue
            scores = []
            for group in groups:
                samples = defaultdict(list)
                for r in group:
                    samples[r[2],r[1]].append(vectors[r[0]])
                templates = defaultdict(list)
                for (animal,_),v in samples.items():
                    templates[animal].append(np.mean(v,axis=0))
                ids = sorted(templates)
                feats = np.vstack([np.mean(templates[x],axis=0) for x in ids])
                delta = np.linalg.norm(feats-vectors[idx],axis=1)
                best = np.flatnonzero(delta<=delta.min()+1e-12)
                scores.extend([int(ids.index(name) in best)/len(best),1/len(ids)])
            match(('id',panel,str(idx),day),scores+[int(flag)])
assert not expected
print('Verified ranks, all matched horizons and all ID scores')

identity = {}
for line in output.read_text().splitlines():
    if line.startswith('identity '):
        _,d,u,k,n,w,prev,j,a,b = line.split()
        identity[d,u,k,n,w,prev,int(j)] = [float(a),float(b)]
total = len(identity)
for (u,k,n),cal in panels.items():
    for d,people in cal.items():
        for w,vals in people.items():
            seen = set()
            for prev in sorted(cal,reverse=True):
                days = (date.fromisoformat(d)-date.fromisoformat(prev)).days
                g = cal[prev]
                if days<2 or w not in g or len(g)<2:
                    continue
                j = int(days>30)+int(days>365)
                if j in seen:
                    continue
                seen.add(j)
                other = median(median(v) for i,v in g.items() if i!=w)
                actual = [abs(log(median(vals)/x)) for x in [median(g[w]),other]]
                assert np.allclose(identity.pop((d,u,k,n,w,prev,j)),actual)
assert not identity
print('Verified date-matched identity contrasts',total)
