"""Enumerate all maximum component-disjoint strict audiolink selections."""
from collections import defaultdict, Counter
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from statistics import mean
import csv
import sys

here = Path(__file__).resolve().parent


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-audiocleanlink-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


source = read(Path(sys.argv[1]),'0577b6c6125720a7870f119520cc6578798a120e04d190298ebc6c2a0d6008fd')
screen = read(Path(sys.argv[2]),'ceda78799c10096e0b46d2cd72505e86df4b8a5ae3fc52bf4485824325e4a427')
meta = {r['clip']:r for r in read(Path(sys.argv[3]),'9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')}
events = read(here/'id-sharedmarks-pairs.csv','0a68a7b31dab402235d0b0d24d20f67f9a173a99c669cc308476427b3e85eeb4')
names = defaultdict(set)
for m in meta.values():
    names[m['component']].add(m['label'])
duplicate = {r['clip'] for r in screen if r['keep']=='0'}
mixed = {i for i,m in meta.items() if len(names[m['component']])>1}
cross = {e[k] for e in events if e['different']=='1' and (e['exact']=='1' or e['partial']=='1')
         for k in ('clip1','clip2')}
assert set(meta)=={r['clip'] for r in screen}
assert mixed=={i for i,m in meta.items() if m['mixed']=='1'}
triples = [(r['query'],r['same'],r['rival']) for r in source]
blocks = [frozenset(meta[c]['component'] for c in tri) for tri in triples]
assert len(set(triples))==2955 and all(len(b)==3 for b in blocks)
assert all(bool(mixed.intersection(t))==bool(int(r['mixed'])) for t,r in zip(triples,source))
support = []
for key,bad in [('all',set()),('duplicate',duplicate),('mixed',mixed),('cross',cross),
                ('duplicate_mixed',duplicate|mixed),('strict',duplicate|mixed|cross)]:
    pool = [i for i,t in enumerate(triples) if not bad.intersection(t)]
    clips = {c for i in pool for c in triples[i]}
    support.append(dict(screen=key,excluded_bank=len(bad),triples=len(pool),clips=len(clips),
                        components=len({meta[c]['component'] for c in clips}),
                        queries=len({triples[i][0] for i in pool}),days=len({source[i]['day'] for i in pool}),
                        names=len({source[i]['name'] for i in pool})))
write('support',support)
print(Counter((source[i]['day'],source[i]['name']) for i in pool))


def maximum(indices):
    # At most one triple per distinct query. Branch over skipping or using it.
    cells = defaultdict(list)
    for i in indices:
        cells[triples[i][0]].append(i)
    choices = sorted(cells.values(),key=len)
    best = []
    def visit(k,taken,used):
        if best and len(taken)+len(choices)-k<len(best[0]):
            return
        if k==len(choices):
            if not best or len(taken)>len(best[0]):
                best.clear()
            best.append(taken)
            return
        for i in choices[k]:
            if blocks[i].isdisjoint(used):
                visit(k+1,taken+(i,),used|blocks[i])
        visit(k+1,taken,used)
    visit(0,(),set())
    return best if indices else []


cuts = [('all','')]+[(key,v) for key in ('day','label')
                    for v in sorted({meta[c][key] for i in pool for c in triples[i]})]
groups = {}
for key,val in cuts:
    remaining = [i for i in pool if not val or all(meta[c][key]!=val for c in triples[i])]
    packs = maximum(remaining)
    groups[key,val] = packs
    print(key,val,len(remaining),len(packs[0]) if packs else 0,len(packs))

import numpy as np
metrics = ('profile','level','shape','duration')
scores = np.array([[int(2*F(r[m])) for m in metrics] for r in source],dtype=np.int64)
assert all(2*F(r[k])==scores[i,j] for i,r in enumerate(source) for j,k in enumerate(metrics))
summary,extremes,coverage,roles = [],[],[],[]
for (key,val),packs in groups.items():
    if not packs:
        continue
    pack = np.array(packs,dtype=np.int32)
    count,n = pack.shape
    base = dict(omit=key,value=val,maximum=n,sets=count)
    freq = np.bincount(pack.ravel(),minlength=len(source))
    possible = np.flatnonzero(freq)
    assert all(len(set.union(*(set(blocks[i]) for i in t)))==3*n for t in (packs[0],packs[-1]))
    for i in possible:
        roles.append(dict(**base,line=i+2,query=triples[i][0],same=triples[i][1],rival=triples[i][2],
                          occurrences=freq[i],mandatory=int(freq[i]==count)))
    rec = dict(**base,possible_triples=len(possible),mandatory_triples=sum(freq==count))
    for role in ('query','same','rival'):
        counts = Counter()
        for i in possible:
            counts[source[i][role]]+=int(freq[i])
        rec[role+'_union'] = len(counts)
        rec[role+'_mandatory'] = ' '.join(sorted(i for i,f in counts.items() if f==count))
    # Integer scale 60 divides evenly by every possible cell size (1..6).
    assert n<=6
    weights = np.zeros_like(pack,dtype=np.int64)
    dates = np.zeros(count,dtype=np.int64)
    labels = np.zeros(count,dtype=np.int64)
    for field,v in cuts[1:]:
        item = 'day' if field=='day' else 'name'
        here_mask = np.array([r[item]==v for r in source])[pack]
        has = here_mask.any(axis=1)
        if field=='day':
            dates += has
        else:
            labels += has
        anyrole = np.array([any(meta[c][field]==v for c in tri) for tri in triples])[pack]
        coverage.append(dict(**base,field=field,block=v,query_sets=int(has.sum()),
                             any_sets=int(anyrole.any(axis=1).sum()),
                             min_queries=int(here_mask.sum(axis=1).min()),max_queries=int(here_mask.sum(axis=1).max())))
        if field!='day' or not has.any():
            continue
        cells = [np.array([r['day']==v and r['name']==name for r in source])[pack]
                 for name in sorted({source[i]['name'] for i in possible if source[i]['day']==v})]
        nlabels = sum(c.any(axis=1).astype(int) for c in cells)
        for cell in cells:
            w = (60//np.maximum(cell.sum(axis=1),1))*(60//np.maximum(nlabels,1))
            weights += cell*w[:,None]
    weights *= (60//dates)[:,None]
    assert np.all(weights.sum(axis=1)==60**3)
    rec.update(min_days=dates.min(),max_days=dates.max(),min_names=labels.min(),max_names=labels.max())
    summary.append(rec)
    for mode,w,den in [('raw',1,2*n),('balanced',weights,2*60**3)]:
        results = {m:(scores[:,j][pack]*w).sum(axis=1) for j,m in enumerate(metrics)}
        for k in metrics[1:]:
            results['vs_'+k] = results['profile']-results[k]
        for m,z in results.items():
            def witness(i):
                return ' '.join(str(j+2) for j in packs[i])
            extremes.append(dict(**base,mode=mode,score=m,low=str(F(int(z.min()),den)),
                                 high=str(F(int(z.max()),den)),negative=int(sum(z<0)),ties=int(sum(z==0)),
                                 positive=int(sum(z>0)),min_lines=witness(z.argmin()),max_lines=witness(z.argmax())))
write('capacity',summary)
write('extremes',extremes)
write('coverage',coverage)
write('roles',roles)

# Independent count via deletion/contraction on the triple conflict graph.
from functools import lru_cache
conflict = {1<<j:sum(1<<k for k,b in enumerate(pool) if blocks[a]&blocks[b])
            for j,a in enumerate(pool)}


@lru_cache(None)
def verify(bits):
    if not bits:
        return 0,1
    v = bits & -bits
    a,m = verify(bits ^ v)
    b,n = verify(bits & ~conflict[v])
    b += 1
    return max(a,b), (m if a>=b else 0)+(n if b>=a else 0)


for (k,v),packs in groups.items():
    vertices = sum(1<<j for j,i in enumerate(pool)
                   if not v or all(meta[c][k]!=v for c in triples[i]))
    assert verify(vertices)==(len(packs[0]),len(packs))
