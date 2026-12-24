"""Enumerate whole-bundle relabellings on the fixed contextpairs panel."""
from collections import Counter
from contextlib import redirect_stdout
import csv
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from io import StringIO
from itertools import permutations, product
from math import factorial, prod, lcm
from pathlib import Path
import runpy
import sys
import tempfile

here = Path(__file__).resolve().parent
script = Path(sys.argv[2])
assert sha256(script.read_bytes()).hexdigest()=='b08f65a20c095df54b48f0fe62c1418ecd4dd7318a049138811d4b7e0cd8d835'
sys.path.insert(0,str(here))
with tempfile.TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
    replay = Path(tmp)/script.name
    replay.write_bytes(script.read_bytes())
    g = runpy.run_path(str(replay))
catalog, cells, credit, center = [g[k] for k in ('catalog','cells','credit','center')]
keys = sorted({(r['unit'],r['kind'],r['n']) for r in cells})
out = []


def audit(key,drop=''):
    u,k,n = key
    base = [r for r in cells if (r['unit'],r['kind'],r['n'])==key
            and drop!=r['pair'] and drop not in r['pair'].split('_')]
    assert base
    days = sorted({r[v] for r in base for v in ('early','late')})
    counts = Counter(r['late'] for r in base)
    by_day = {d:{w:ds[d] for w,ds in catalog[key].items() if d in ds and w!=drop} for d in days}
    options = {d:[dict(zip(v,p)) for p in permutations(v)] for d,v in by_day.items()}

    @lru_cache(None)
    def score(d,e,a,b,x,y):
        scores = []
        for j in (0,1):
            p,q = (center([r[j] for r in by_day[d][w]]) for w in (a,b))
            pairs = list(product(by_day[e][x],by_day[e][y]))
            ticks = sum(int(2*credit(p,q,v[j],z[j])) for v,z in pairs)
            scores.append(Fraction(ticks,2*len(pairs)*counts[e]*len(counts)))
        return scores[0],scores[0]-scores[1]

    tables = []
    for r in base:
        d,e = r['early'],r['late']
        a,b = r['pair'].split('_')
        t = [[score(d,e,p[a],p[b],q[a],q[b]) for q in options[e]] for p in options[d]]
        tables.append((days.index(d),days.index(e),t))
    scale = lcm(*(x.denominator for _,_,t in tables for row in t for v in row for x in v))
    tables = [(i,j,[[(int(a*scale),int(b*scale)) for a,b in row] for row in t])
              for i,j,t in tables]
    freq = Counter()
    for assignment in product(*(range(len(options[d])) for d in days)):
        shape = gap = 0
        for i,j,t in tables:
            a,b = t[assignment[i]][assignment[j]]
            shape+=a
            gap+=b
        freq[shape,gap]+=1
    N = freq.total()
    assert N==prod(factorial(len(v)) for v in by_day.values())
    observed = next(iter(freq))
    for j,label in enumerate(('shape','shape_minus_duration')):
        marginal = Counter()
        for v,c in freq.items():
            marginal[v[j]]+=c
        obs = observed[j]
        assert abs(obs/scale-(g['avg'](base,'late','shape')-
                   (g['avg'](base,'late','duration') if j else 0)))<1.1e-8
        assert sum(x*c for x,c in marginal.items())==(0 if j else N*scale//2)
        tail = sum(c for x,c in marginal.items() if x>=obs)
        out.append(dict(unit=u,kind=k,n=n,drop=drop or 'none',metric=label,
                        cells=len(base),days=len(days),late=len(counts),
                        roster='x'.join(str(len(v)) for v in by_day.values()),
                        permutations=N,distinct=len(marginal),observed=round(obs/scale,8),
                        equal=marginal[obs],tail=tail,fraction=str(Fraction(tail,N)),
                        nominal=str(Fraction(1,N)),minimum=str(Fraction(marginal[max(marginal)],N)),
                        family='' if drop else str(min(Fraction(1),Fraction(tail*2*len(keys),N)))))


for key in keys:
    audit(key)
for drop in ('5562','6058','5562_6058'):
    audit((8,'5R1',5),drop)
with (here/'id-contextperm.csv').open('w',newline='') as f:
    writer = csv.DictWriter(f,fieldnames=out[0],lineterminator='\n')
    writer.writeheader()
    writer.writerows(out)
