"""Relaxed necessary velocity bound on the three fixed S09 receivers."""
import hashlib
import json
import sys
from itertools import combinations
from pathlib import Path

path = Path(sys.argv[1])
assert hashlib.sha256(path.read_bytes()).hexdigest() == 'f395ab1398fd080130bb22dc8b3eb122726283b0b038d639e23314cf0014c502'
rows = [json.loads(x) for x in path.read_text().splitlines()]
days = sorted({r['file'][:10] for r in rows})
print(len(rows),'pairs',len({r['file'] for r in rows}),'files',len(days),'dates')


def bound(ticks, i, j, error):
    # Both orders are allowed. With strictly positive L and H > L,
    # the other orientation must have a nonpositive upper endpoint.
    dt = [t[j]-t[i] for t in ticks]
    def speed(high, low):
        h,l = high-2*error, low+2*error
        if l <= 0:
            return float('inf')
        return 1469*max(h-l,0)/(h+l) if h>l else 0
    return min(speed(max(dt),min(dt)),speed(-min(dt),-max(dt)))


def audit(row,error):
    pairs = {(i,j):bound(row['ticks'],i,j,error) for i,j in combinations(range(8),2)}
    def split(left):
        return max(v for (a,b),v in pairs.items() if (a in left)==(b in left))
    return max(pairs.values()),split({0,1,2,3}),split({0,1,2,7})


def counts(scores,cap):
    return (len(scores),sum(u<=cap for u,a,b in scores),sum(a<=cap for u,a,b in scores),
            sum(b<=cap for u,a,b in scores),sum(a<=cap<u for u,a,b in scores))


print('error_ms cap n single_ok split_ok swap_ok only_split_vs_single')
for e in (0,5,50,150):
    vals = [audit(r,e) for r in rows]
    for v in (5,10,20):
        print(e/50,v,*counts(vals,v))
    if e==50:
        for day in days:
            own = [s for r,s in zip(rows,vals) if r['file'].startswith(day)]
            rest = [s for r,s in zip(rows,vals) if not r['file'].startswith(day)]
            print(day,*counts(own,10),'omit',*counts(rest,10))
        for i in (0,1,2):
            j = min(range(len(rows)), key=lambda k:vals[k][i])
            print('minimum for column',i,'line',j+1,rows[j]['file'],round(vals[j][i],4))
        print('largest within-path bound',round(max(x[1] for x in vals),4))
