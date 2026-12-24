"""Replay the June layer test. Times in local seconds from midnight."""
import hashlib
import math
import sys
from collections import Counter, defaultdict
from itertools import pairwise
from statistics import median, mean

SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"


def read(path):
    raw = [defaultdict(list), defaultdict(list)]
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for line in stream:
            digest.update(line)
            if b'sw03_165' in line:
                _, s, tag, z = line.split()
                i = [b'"sw03_165a"', b'"sw03_165b"'].index(tag)
                s, z = float(s), float(z)
                if math.isfinite(s) and s >= 0 and math.isfinite(z):
                    raw[i][s].append(z)
    assert digest.hexdigest() == SHA
    for marks in raw:
        print(sum(map(len, marks.values())), len(marks), min(marks), max(marks))
    return [[(s, median(v)) for s, v in sorted(m.items())] for m in raw]


def bins(rows, start, end, sparse):
    grouped = defaultdict(list)
    last = -math.inf
    run = 0
    for s, z in rows:
        t = start + s
        if t > end:
            break
        run += t - last > 180
        last = t
        grouped[30 * math.ceil(t / 30)].append((t, z, run))
    result = {}
    for t, marks in grouped.items():
        times, depths, runs = zip(*marks)
        gaps = [b-a for a, b in pairwise(times)]
        covered = (times[-1] >= t-10 if sparse else
                   times[0] <= t-27 and times[-1] >= t-3 and max(gaps) <= 5)
        if len(times) >= 10 and covered:
            result[t] = depths[-1], median(gaps), runs[-1], min(depths) > 100
    return result


def decide(a, b, t):
    if not all(s in x and x[s][3] for x in (a, b) for s in (t-60, t-30, t)):
        return "history"
    target, pace, ar, _ = a[t]
    z, own, br, _ = b[t]
    if abs(target-z) < 30:
        return "near"
    fast = pace <= .9*a[t-30][1]
    if not fast and pace < a[t-30][1]:
        return "middle"
    v = z-b[t-30][0]
    key = (ar, br, target > z, (v > 5)-(v < -5))
    features = [target/100, z/100, own/.1, b[t-30][1]/.1, a[t-30][1]/.1, t/600]
    features.extend((x[s][0]-x[s-30][0])/15 for x in (a, b) for s in (t, t-30))
    return fast, key, features


def residual(a, b, t, lag):
    goal = a[t][0]
    s = t-lag
    return abs(goal-2*b[s][0]+b[s-30][0])-abs(goal-b[s+30][0])


def replay(data, shift, sparse):
    starts = [815*60+shift, 818*60]
    traces = [bins(rows, start, end*60, sparse)
              for rows, start, end in zip(data, starts, (1819, 1805))]
    matched = {}
    groups = defaultdict(list)
    directions = []
    prior = defaultdict(list)
    for i in range(2):
        a, b = traces[i], traces[1-i]
        counts = Counter()
        controls = defaultdict(dict)
        cases = []
        values = []
        for t in range(math.ceil((max(starts)+90)/30)*30, 1805*60, 30):
            if t+30 >= 1021*60 and t-90 <= 1141*60:
                counts["air"] += 1
                continue
            d = decide(a, b, t)
            if isinstance(d, str):
                counts[d] += 1
                continue
            if shift == 0:
                assert d == decide(*({s: x[s] for s in (t-60, t-30, t)}
                                      for x in (a, b)), t)
            fast, key, features = d
            counts["fast" if fast else "control"] += 1
            if fast:
                cases.append((t, key, features))
            else:
                controls[key][t] = features
        for t, key, f in cases:
            pool = controls[key]
            choices = [(sum(abs(x-y) for x, y in zip(f, g)), u)
                       for u, g in pool.items() if 120 <= abs(t-u) <= 600]
            if not choices:
                counts["unmatched"] += 1
                continue
            _, u = min(choices)
            del pool[u]
            if t+30 not in b or u+30 not in b:
                counts["missing fast"] += t+30 not in b
                counts["missing control"] += u+30 not in b
                counts["dropped"] += 1
                continue
            pair = key[:2][::1-2*i]
            gain = residual(a,b,t,0)-residual(a,b,u,0)
            matched[i, t, u] = gain
            groups[pair].append(gain)
            prior[pair].append(residual(a,b,t,30)-residual(a,b,u,30))
            values.append(gain)
            if shift == 0 and "--pairs" in sys.argv:
                print(i, t, u, *pair, gain, prior[pair][-1])
        if not shift:
            print(i, counts, len(values), sum(v > 0 for v in values))
        directions.append((len(values), round(mean(values), 4) if values else None))
    scores = list(map(mean, groups.values()))
    print(shift, directions, len(scores), mean(scores) if scores else None)
    if not shift and len(scores) > 1:
        for pair, vs in sorted(groups.items()):
            print(pair, len(vs), round(mean(vs), 4), round(mean(prior[pair]), 4))
        drop = [(sum(scores)-s)/(len(scores)-1) for s in scores]
        print("prior", mean(map(mean, prior.values())), "deletion", min(drop), max(drop))
    return matched


if __name__ == "__main__":
    data = read(sys.argv[1])
    for sparse in (False, True):
        print("sparse", sparse)
        for offset in (0, -60, -1, 1, 60, -600, 600, 9060):
            result = replay(data, offset, sparse)
            if offset == 0:
                reference = result
            elif sparse:
                common = result.keys() & reference.keys()
                flips = sum(result[k]*reference[k] < 0 for k in common)
                print("same direction and times", len(common), "sign flips", flips)
