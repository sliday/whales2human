"""Replay level-switch-plan.md with a local clall.txt."""
import hashlib
import sys
from bisect import bisect_right
from collections import Counter
from decimal import Decimal
from pathlib import Path
from statistics import median, mean


def read(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024**2), b""):
            digest.update(block)
    if digest.hexdigest() != "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2":
        raise ValueError("Unexpected clall.txt digest")
    data = {"a": {}, "b": {}}
    with path.open() as source:
        for line in source:
            if '"pm13_061' in line:
                _, t, tag, z = line.split()
                data[tag[-2]].setdefault(Decimal(t), Decimal(z))
    return {k: (sorted(v), v) for k, v in data.items()}


def last(track, t):
    times, depths = track
    i = bisect_right(times, t)
    if i and times[i-1] >= t-2:
        return depths[times[i-1]]


def tight(track, t):
    times, _ = track
    i = bisect_right(times, t)
    if i < 11 or times[i-1] < t-2:
        return None
    gaps = [times[j]-times[j-1] for j in range(i-10, i)]
    if min(gaps)*10 >= 1 and max(gaps) <= 2:
        return median(gaps[5:])*10 <= median(gaps[:5])*9


def forecast(b, a, t, u):
    z = [last(b, t-k) for k in (60, 30, 0)]
    if None in z or min(z) < 100:
        return 'depth'
    x, y = z[1]-z[0], z[2]-z[1]
    if x*y <= 0 or min(abs(x), abs(y)) < 3:
        return 'trend'
    own, cue, stale = tight(b, t), tight(a, u), tight(a, u-120)
    if None in (own, cue, stale):
        return 'rhythm'
    brake = 2*abs(y) <= abs(x)
    return (25 if brake or own else 10), cue, stale, brake, z[2], y


def replay(data, d):
    counts, rows = Counter(), {}
    for name, other, shift in [('a','b',-d), ('b','a',d)]:
        b, a = data[name], data[other]
        times = b[0]
        starts = [times[0]] + [y for x,y in zip(times,times[1:]) if y-x > 300]
        for t in range(30, int(times[-1])+1, 30):
            u = t+shift
            f = forecast(b, a, t, u)
            if d == 2700:
                def truncate(track, end):
                    return track[0][:bisect_right(track[0], end)], track[1]
                assert f == forecast(truncate(b,t), truncate(a,u), t, u)
            if isinstance(f, str):
                counts[name, f] += 1
                continue
            p, cue, stale, brake, z, y = f
            end = last(b, t+30)
            counts[name, 'missing' if end is None else 'complete', int(cue)] += 1
            if end is None:
                continue
            rev = (end-z)*(1 if y > 0 else -1) <= -3
            run = name + str(bisect_right(starts,t))
            rows[name,t] = run, p, cue, stale, brake, rev
    return rows, counts


def scores(rows):
    def losses(r):
        _, p, c, s, b, y = r
        base = (100*y-p)**2
        return (base, base-(100*y-p-15*c)**2, base-(100*y-p-15*s)**2,
                (100*b-p)**2-(100*b-p-15*c)**2)
    return [round(mean(v)/10000, 8) for v in zip(*map(losses, rows))]


def main(data):
    nominal, counts = replay(data,2700)
    print(counts)
    print('run, baseline %, tight, stale, braking, reversal')
    print(Counter(nominal.values()))
    print('baseline loss, gains fresh/stale/pre')
    print(scores(nominal.values()))
    for group in ['a','b'] + sorted({r[0] for r in nominal.values()}):
        sub = [r for r in nominal.values() if r[0].startswith(group)]
        print(group,len(sub),scores(sub), 'omit',scores(
            r for r in nominal.values() if not r[0].startswith(group)))
    for key, (run,p,c,s,b,y) in nominal.items():
        if (p+15*c >= 25) != y:
            print('miss' if y else 'false',key)
    grid = []
    # Post hoc sensitivity of the forecasts changed by the nominal cue.
    retained = Counter({key: 0 for key, r in nominal.items() if r[2]})
    for d in range(2640,2761):
        rows, counts = replay(data,d)
        for key in retained:
            if key in rows and rows[key][2]:
                retained[key] += 1
        runs = Counter((r[0],r[2]) for r in rows.values())
        supported = [sum((g,False) in runs for g,c in runs if c and g[0]==n)
                     for n in 'ab']
        common = rows.keys() & nominal.keys()
        changed = sum(rows[k][2]!=nominal[k][2] for k in common)
        _, gain, stale, prior = scores(rows.values())
        support = min(supported) >= 2
        better = gain > max(0, stale, prior)
        grid.append((support, gain > 0, better, support and better))
        if abs(d-2700) == 1:
            print(d, 'flips', sorted(k for k in common if rows[k][2]!=nominal[k][2]))
        print('grid',d,len(rows),*supported,len(rows.keys() ^ nominal.keys()),
              changed,*scores(rows.values()),dict(counts))
    print("offsets retaining each nominal cue", retained)


    print('support, positive, beats controls and zero, both', *map(sum, zip(*grid)))


if __name__ == '__main__':
    main(read(Path(sys.argv[1])))
