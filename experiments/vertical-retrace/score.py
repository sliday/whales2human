"""Run from the repository root with clall.txt as the only argument."""
import hashlib
import itertools
import math
import sys
from bisect import bisect_right
from collections import Counter
from statistics import mean

DAYS = dict(sw02_254=[40164, 37731, 38055], sw03_253=[0, 582.55, 2363.91],
            pm10_222=[44400, 45360], pm10_228=[36960, 43560])
SHA = '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'


def read(path):
    offsets = {day+c: v for day, vs in DAYS.items() for c, v in zip('abc', vs)}
    rows = {k: {} for k in offsets}
    with open(path, 'rb') as f:
        digest = hashlib.sha256()
        for block in iter(lambda: f.read(1048576), b''):
            digest.update(block)
        if digest.hexdigest() != SHA:
            raise ValueError('Wrong S429C file')
    with open(path) as f:
        next(f)
        for line in f:
            _, s, tag, z = line.split()
            tag = tag.strip('"')
            if tag in rows and 'NA' not in (s, z):
                t = float(s) + offsets[tag]
                if math.isfinite(t) and math.isfinite(float(z)):
                    if not tag.startswith('sw02') or t >= 55200:
                        rows[tag][t] = float(z)
    return rows


class Track:
    def __init__(self, rows, shift=0):
        self.ts = [t+shift for t in sorted(rows)]
        self.z = [rows[t] for t in sorted(rows)]
        self.bout = [0]
        for a, b in zip(self.ts,self.ts[1:]):
            self.bout.append(self.bout[-1] + (b-a >= 480))

    def sample(self, t):
        i = bisect_right(self.ts, t)-1
        if i >= 0 and t-self.ts[i] <= 5:
            return self.z[i]

    def features(self, t):
        end = bisect_right(self.ts, t)
        return (self.bout[end-1], end-bisect_right(self.ts, t-60),
                self.sample(t), self.sample(t)-self.sample(t-60))


def compatible(x, y):
    for i, (u, v) in enumerate(zip(x, y)):
        if u[0] != v[0] or abs(u[2]-v[2]) > 100 or abs(u[3]-v[3]) > 30:
            return False
        if (abs(u[1]-v[1]) < 10 if i == 0 else abs(u[1]-v[1]) > 20):
            return False
    return True


def matches(a, b, counts, end=None):
    if end is None:
        end = int(b.ts[-1])
    pool = {}
    for t in range(math.ceil(b.ts[0]/120)*120, end+1, 120):
        counts['grid'] += 1
        if any((r.sample(t-k) or 0) < 100 for r in (a,b) for k in (0,60)):
            continue
        if any(b.sample(t-k) is None for k in (120,100,80,40,20)):
            continue
        counts['eligible'] += 1
        x = a.features(t), b.features(t)
        for s in range(t-120, t-901, -120):
            if s in pool and compatible(x, pool[s]):
                y = pool.pop(s)
                counts['matched'] += 1
                yield (*((t,s) if x[0][1] > y[0][1] else (s,t)), x[1][0])
                break
        else:
            pool[t] = x
    counts['unused'] += len(pool)


def retrace(z):
    return (sum(abs(y-x) for x,y in zip(z,z[1:]))-abs(z[-1]-z[0]))/2


def outcome(b, t):
    z = [b.sample(t+k) for k in range(-120,61,20)]
    if None not in z:
        return [retrace(z[i:i+4]) for i in (0,3,6)]


def score(rows, shift):
    dates = []
    keys = []
    for day in DAYS:
        counts = Counter()
        bouts = set()
        results = []
        for A,B in itertools.permutations([k for k in rows if k.startswith(day)],2):
            a,b = Track(rows[A], shift), Track(rows[B])
            for h,l,j in matches(a,b,counts):
                x,y = outcome(b,h), outcome(b,l)
                counts['lostHigh'] += x is None
                counts['lostLow'] += y is None
                if x is None or y is None:
                    continue
                bouts.add((B,j))
                p,c,f = [u-v for u,v in zip(x,y)]
                results.append((p,c,f,f-c,x[-1],y[-1]))
                keys.append((A,B,h,l))
                if shift == 0 and f <= c:
                    print('miss', A,B,h,l,round(f-c,4))
        print(shift, day, dict(counts), 'bouts',len(bouts),'complete',len(results),
              'positive',sum(r[3]>0 for r in results))
        if results:
            dates.append(list(map(mean,zip(*results))))
            print('pre concurrent future primary high low', *(round(x,5) for x in dates[-1]))
    if dates:
        d = [x[3] for x in dates]
        flips = [sum(x*y for x,y in zip(d,s)) for s in itertools.product([-1,1],repeat=len(d))]
        print('equal', shift, *(round(mean(x),5) for x in zip(*dates)),
              'tail',sum(y>=sum(d) for y in flips),len(flips),
              'omit', [round(mean(d[:i]+d[i+1:]),5) for i in range(len(d)) if len(d)>1])
    return set(keys)


if __name__ == '__main__':
    rows = read(sys.argv[1])
    for tag,r in rows.items():
        print(tag,len(r),min(r),max(r))
    base = score(rows,0)
    for shift in (-60,60,-300,300):
        other = score(rows,shift)
        print('removed added',len(base-other),len(other-base))
