"""Small direct placement and product checks, including immobile cells."""
from collections import Counter
from itertools import product
from pathlib import Path
import sys
import random
sys.path.insert(0,str(Path(__file__).parent.resolve()))
from id_clockexact import count,recount,combine,state,Fraction

rng = random.Random(2312)
for _ in range(500):
    shifts = [(-rng.randint(0,10),rng.randint(0,10)) for j in range(2)]
    times = [[2,7,14],[4,10,20]]
    blockers = rng.sample(range(-10,26,4),rng.randint(0,4))
    radius = rng.randint(0,3)
    direct = Counter()
    ds = set()
    for x,y in product(*(range(a,b+1) for a,b in shifts)):
        pos = sorted([u+x for u in times[0]]+[v+y for v in times[1]]+blockers)
        if min(b-a for a,b in zip(pos,pos[1:]))>radius:
            direct[state(times,blockers,x,y)] += 1
            ds.add(x-y)
    assert (direct,len(ds))==count(shifts,times,blockers,radius)
    assert sum(direct.values())==recount(shifts,times,blockers,radius)

for target in range(-3,4):
    rows = []
    for i in range(3):
        rows.append(dict(alt_only=i+1,nested_only=3-i,both=2,neither=1,
                         alt=int(i<target),nested=int(i<-target),contrasts=3))
    scores = list(product(*[[1]*r['alt_only']+[-1]*r['nested_only']+[0]*3 for r in rows]))
    assert combine(rows)['exact']==Fraction(sum(sum(s)>=target for s in scores),len(scores))
print('500 direct placement checks and 7 convolution checks passed')
