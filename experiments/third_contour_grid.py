"""Exact post hoc later-panel support check. Python 3.10+, one data directory argument."""
import csv
import hashlib
import io
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path


def roster(data):
    # Assayag et al. S19A. No 061b on the six later dates, so no S01 repairs.
    p = data / 'S19A/retagged.csv'
    if not p.is_file() or p.is_symlink() or p.stat().st_size != 2258170:
        raise ValueError('Check S19A input')
    raw = p.read_bytes()
    if hashlib.sha256(raw).hexdigest() != '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856':
        raise ValueError('Check S19A release')
    ends = dict(zip('091a 097a 100b 103a 115b 134a'.split(), (403041,265737,382230,446952,94948,261749)))
    chains = defaultdict(list)
    for i, row in enumerate(csv.DictReader(io.StringIO(raw.decode())), 2):
        tag, role = row['Tag'][2:], int(row['Whale'])
        if tag in ends and role > 1 and row['Focal'] == '0.0':
            chains[tag, row['REC'], role].append((F(row['TsTo']), i, F(row['ICI1'] or 0), F(row['ICI2'] or 0)))
    trials = []
    for (tag, _, _), calls in chains.items():
        calls.sort()
        counts = Counter(t for t, *_ in calls)
        for a,b,c in zip(calls, calls[1:], calls[2:]):
            t = c[0] + F(4,5)
            if t < 14 or 10*t+25 >= ends[tag] or not (1 <= b[0]-a[0] <= 10 and 1 <= c[0]-b[0] <= 10):
                continue
            if all(counts[s] == 1 and min(x,y) >= F(1,100) and x+y <= F(4,5) for s,_,x,y in (a,b,c)):
                trials.append((tag, t, c[1], tuple(y/x for _,_,x,y in (a,b,c))))
    stop = Counter()
    reserved = []
    for tag,t,_,cell in sorted(trials):
        if t >= stop[tag]:
            reserved.append((tag,cell))
            stop[tag] = t+2
    assert (len(reserved), len(trials)) == (170,176)
    return reserved, [(tag,cell) for tag,_,_,cell in trials]


# a + b sqrt(2). All comparisons are exact. Float conversion is for printing.
class Q:
    def __init__(self, a=0, b=0):
        self.a, self.b = F(a), F(b)

    def __add__(x,y):
        return Q(x.a+y.a, x.b+y.b)

    def __sub__(x,y):
        return Q(x.a-y.a, x.b-y.b)

    def __mul__(x,y):
        return Q(x.a*y.a+2*x.b*y.b, x.a*y.b+x.b*y.a)

    def __truediv__(x,y):
        d = y.a*y.a-2*y.b*y.b
        return x * Q(y.a/d,-y.b/d)

    def __bool__(x):
        return bool(x.a or x.b)

    def __gt__(x,y):
        a, b = x.a-y.a, x.b-y.b
        if a*b >= 0:
            return a > 0 or b > 0
        return (a > 0) == (a*a > 2*b*b)

    def __float__(x):
        return float(x.a)+2**.5*float(x.b)


@lru_cache(None)
def cues(cell, m):
    def k(i,j):
        n = 2*abs(cell[i]-cell[j])//m
        return Q(0,F(1,2**((n+1)//2))) if n%2 else Q(F(1,2**(n//2)))
    return tuple(k(j,h)*(Q(1)-k(i,j))*(Q(1)-k(i,h)) for i,j,h in ((0,1,2),(1,2,0),(2,0,1)))


def subtract(x, a, y):
    for k,v in y.items():
        x[k] = x.get(k,0) - a*v
        if not x[k]:
            del x[k]


def contrasts(cells):
    # Each dependent row gives a new pair-annihilating contrast.
    pivots = {}
    for t in sorted(cells):
        row = {(i,j,t[i],t[j]): F(1) for i,j in ((0,1),(0,2),(1,2))}
        c = {t:F(1)}
        while row:
            p = min(row)
            a = row[p]
            if p not in pivots:
                pivots[p] = [{k:v/a for k,v in b.items()} for b in (row,c)]
                break
            subtract(row,a,pivots[p][0])
            subtract(c,a,pivots[p][1])
        else:
            yield c


def project(w,m,at_zero):
    # W = diagonal of cell masses. Orthogonalize the contrasts under W^-1.
    basis = []
    gram = [[Q() for _ in range(3)] for _ in range(3)]
    for c in contrasts(w):
        for d,norm in basis:
            dot = sum(x*d.get(t,0)/w[t] for t,x in c.items())
            if dot:
                subtract(c,dot/norm,d)
        norm = sum(x*x/w[t] for t,x in c.items())
        basis.append((c,norm))
        v = [sum((Q(x)*cues(t,m)[i] for t,x in c.items()),Q()) for i in range(3)]
        for i in range(3):
            for j in range(3):
                gram[i][j] += v[i]*v[j]/Q(norm)
    # Gram now describes the three cues after all arbitrary pair effects.
    if at_zero and m == 2:
        # At zero origin, the pair-adjusted B is A, and C is -A / sqrt(2).
        for row in gram:
            assert not (row[0]-row[1]) and not (row[2]+Q(0,F(1,2))*row[0])
    rank = len(w)-len(basis)
    added = []
    for i in range(3):
        pivot = gram[i][i]
        added.append(int(bool(pivot)))
        if pivot:
            assert pivot > Q()
            for j in range(i+1,3):
                for h in range(i+1,3):
                    gram[j][h] -= gram[j][i]*gram[i][h]/pivot
    energy = gram[2][2]
    mean = sum((Q(p)*cues(t,m)[2] for t,p in w.items()),Q())
    variance = sum((Q(p)*(cues(t,m)[2]-mean)*(cues(t,m)[2]-mean) for t,p in w.items()),Q())
    assert variance > Q() and Q(1)/Q(10000) > energy and variance*Q(41)/Q(10000) > energy
    return rank, added, energy, energy/variance


def sweep(rows,m):
    # One shared origin s in bin widths. Index = floor(m log_1.25(x) + .5 - s).
    base = F(5,4)
    bins, breaks = {}, {}
    for x in {x for _,cell in rows for x in cell}:
        q, j = x**m, 0
        while q*q > base:
            q, j = q/base, j+1
        while q*q < 1/base:
            q, j = q*base, j-1
        assert 1/base < q*q < base and q not in breaks
        bins[x], breaks[q] = j, x
    # Each exact breakpoint .5+log_1.25(q) belongs to its left interval.
    # After the last, all indices decrease by one, leaving the same differences.
    counts = Counter(tag for tag,_ in rows)
    max_e = max_f = Q()
    adds = 0
    for i,q in enumerate(sorted(breaks)):
        w = Counter()
        for tag,cell in rows:
            w[tuple(bins[x] for x in cell)] += F(1,len(counts)*counts[tag])
        rank, added, e, f = project(w,m,i == 0)
        if i == 0:
            print(len(rows), 'step', 1/m, 'zero origin cells, pair rank, A/B/C gains', len(w),rank,added)
        max_e, max_f = max(max_e,e), max(max_f,f)
        adds += added[2]
        bins[breaks[q]] -= 1
    # Exact comparisons to all displayed table bounds.
    rms, frac = {(170,1):(7938,40222), (170,2):(3962,15218),
                 (176,1):(7705,37540), (176,2):(4003,15169)}[len(rows),m]
    assert Q(F(2*rms+1, 2000000)**2) > max_e > Q(F(2*rms-1, 2000000)**2)
    assert Q(F(2*frac+1, 20000000)) > max_f > Q(F(2*frac-1, 20000000))
    print('intervals',len(breaks),'C adds',adds,'max RMS %.9f, max fraction %.9f' % (float(max_e)**.5,float(max_f)))


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    for rows in roster(Path(sys.argv[1])):
        for m in (1,2):
            sweep(rows,m)
