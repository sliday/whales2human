"""Independent nominal-clock check by range searches on elapsed times."""
from bisect import bisect_right
from collections import defaultdict
from statistics import median, mean
import sys

streams = {b'"sw03_165a"': defaultdict(list), b'"sw03_165b"': defaultdict(list)}
with open(sys.argv[1], 'rb') as source:
    for row in source:
        if b'sw03_165' in row:
            _, s, k, z = row.split()
            streams[k][float(s)].append(float(z))


def samples(stream, offset, strict):
    times = sorted(stream)
    cuts = [y for x, y in zip(times, times[1:]) if y-x > 180]
    out = {}
    for minute in range(1637, 3610):
        edge = minute*30-offset
        ts = times[bisect_right(times, edge-30):bisect_right(times, edge)]
        if len(ts) < 10 or edge-ts[-1] > (3 if strict else 10):
            continue
        gaps = [y-x for x,y in zip(ts, ts[1:])]
        if strict and (max(gaps) > 5 or ts[0] < edge-30 or ts[0] > edge-27):
            continue
        out[minute] = (median(stream[ts[-1]]), median(gaps),
                       bisect_right(cuts, ts[-1])+1, min(map(min, map(stream.get, ts))) > 100)
    return out


def check(strict):
    x, y = [samples(s, o, strict) for s,o in zip(streams.values(), [48900, 49080])]
    valid = [j for j in range(1639, 3610) if not 2041 <= j <= 2285
             and all(k in r and r[k][-1] for r in (x,y) for k in range(j-2,j+1))]
    if strict:
        print("sole history, local seconds", [j*30 for j in valid])
        assert len(valid) == 1
        return
    groups = defaultdict(list)
    for sender, receiver in [(x,y),(y,x)]:
        def state(j):
            a, b = sender[j][0], receiver[j][0]
            m = b-receiver[j-1][0]
            return x[j][2], y[j][2], a>b, abs(m)<=5 or (2 if m>0 else 3)

        def vector(j):
            return ([r[j][0]/100 for r in (sender,receiver)]
                    + [(r[k][0]-r[k-1][0])/15 for r in (sender,receiver) for k in (j,j-1)]
                    + [receiver[j][1]*10, receiver[j-1][1]*10, sender[j-1][1]*10, j/20])

        def error(j):
            a = sender[j][0]
            z = [receiver[k][0] for k in (j-1,j,j+1)]
            closure = lambda b: abs(a-z[1])-abs(a-b)
            return closure(z[2])-closure(2*z[1]-z[0])

        pool = [j for j in valid if abs(x[j][0]-y[j][0]) >= 30]
        controls = [j for j in pool if sender[j][1] >= sender[j-1][1]]
        for j in pool:
            if sender[j][1] > .9*sender[j-1][1]:
                continue
            candidates = [k for k in controls if 4 <= abs(k-j) <= 20 and state(k)==state(j)]
            if candidates:
                k = min(candidates, key=lambda k: sum(abs(u-v) for u,v in zip(vector(j),vector(k))))
                controls.remove(k)
                if j+1 in receiver and k+1 in receiver:
                    groups[state(j)[:2]].append(error(j)-error(k))
    print(len(valid), sum(map(len,groups.values())), len(groups), mean(map(mean, groups.values())))


check(True)
check(False)
