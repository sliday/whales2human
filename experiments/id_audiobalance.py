"""Maximum disjoint packing of frozen audiolink triples."""
from decimal import Decimal as D
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import mean
import csv
import sys
import numpy as np
from scipy.optimize import milp,Bounds,LinearConstraint
from scipy.sparse import csc_matrix

here = Path(__file__).resolve().parent


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-audiobalance-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


dc = read(Path(sys.argv[1])/'S01/DominicaCodas.csv','53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45')
meta = {r['clip']:r for r in read(Path(sys.argv[2]),'9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')}
rows = read(Path(sys.argv[3]),'0577b6c6125720a7870f119520cc6578798a120e04d190298ebc6c2a0d6008fd')
assert len(rows)==2955 and len(meta)==231
gaps = {}
for i,m in meta.items():
    s = dc[int(m['line'])-2]
    assert s['IDN']==m['label']
    gaps[i] = tuple(D(s[f'ICI{j}']) for j in range(1,int(s['nClicks'])))
    assert min(gaps[i])>0
near,blocked = [],set()
for i,j in combinations(meta,2):
    if len(gaps[i])!=len(gaps[j]):
        continue
    delta = max(abs(a-b) for a,b in zip(gaps[i],gaps[j]))
    if delta<D('.002'):
        same = meta[i]['day']==meta[j]['day']
        near.append(dict(a=i,b=j,max_ms=delta*1000,same_day=int(same)))
        if same:
            blocked.update((i,j))
write('near',near)
clips = [(r['query'],r['same'],r['rival']) for r in rows]
blocks = [tuple(meta[c]['component'] for c in tri) for tri in clips]
for (a,b,c),r,group in zip(clips,rows,blocks,strict=True):
    assert len(set(group))==3
    assert meta[a]['day']==r['day']>r['earlier']==meta[b]['day']==meta[c]['day']
    assert meta[a]['label']==meta[b]['label']==r['name']!=r['other']==meta[c]['label']

metrics = ('profile','level','shape','duration')
def stats(ids):
    if not ids:
        return dict(n=0)
    cells = {}
    for i in ids:
        r = rows[i]
        cells.setdefault(r['day'],{}).setdefault(r['name'],[]).append(i)
    out = dict(n=len(ids),days=len(cells),names=len({rows[i]['name'] for i in ids}))
    for k in metrics:
        out[k] = mean(mean(mean(float(rows[i][k]) for i in v) for v in m.values()) for m in cells.values())
        out['raw_'+k] = mean(float(rows[i][k]) for i in ids)
    for k in metrics[1:]:
        out['vs_'+k] = round(out['profile']-out[k],12)
        out['raw_vs_'+k] = round(out['raw_profile']-out['raw_'+k],12)
    return out


packs,breakdown = [],[]
for panel,excluded in [('original',set()),('screen',blocked)]:
    ids = [i for i,t in enumerate(clips) if not excluded.intersection(t)]
    comps = sorted({c for i in ids for c in blocks[i]})
    matrix = csc_matrix([[int(c in blocks[i]) for i in ids] for c in comps])
    constraints = [LinearConstraint(matrix,0,1)]
    def solve(obj):
        result = milp(-obj,integrality=1,bounds=Bounds(0,1),constraints=constraints,
                      options={'mip_rel_gap':0.0})
        assert result.success and result.mip_gap<1e-10
        take = [ids[j] for j in np.flatnonzero(result.x>.5)]
        assert len({c for i in take for c in blocks[i]})==3*len(take)
        assert np.allclose(result.x,np.rint(result.x),atol=1e-6)
        return take
    ones = np.ones(len(ids))
    maximum = len(solve(ones))
    print(panel,len(ids),len(comps),maximum,flush=True)
    constraints.append(LinearConstraint(ones,maximum,maximum))
    rng = np.random.default_rng(2535)
    targets = [(f'random{j:02}',rng.random(len(ids))) for j in range(64)]
    for k in ('level','shape'):
        gain = np.array([float(rows[i]['profile'])-float(rows[i][k]) for i in ids])
        targets.extend([(k+'_min',-gain),(k+'_max',gain)])
    for tag,obj in targets:
        take = solve(obj)
        assert len(take)==maximum
        base = dict(panel=panel,tag=tag)
        packs.append(dict(**base,eligible=len(ids),components=len(comps),
                          lines=' '.join(str(i+2) for i in take),**stats(take)))
        if not tag.startswith('random'):
            continue
        breakdown.append(dict(**base,cut='all',value='',**stats(take)))
        for key,other in [('day','earlier'),('name','other')]:
            for val in sorted({r[v] for r in rows for v in (key,other)}):
                for cut,pool in [(key,[i for i in take if rows[i][key]==val]),
                                 ('omit_'+key,[i for i in take if val not in (rows[i][key],rows[i][other])])]:
                    breakdown.append(dict(**base,cut=cut,value=val,**stats(pool)))
write('packs',packs)
write('breakdown',breakdown)
