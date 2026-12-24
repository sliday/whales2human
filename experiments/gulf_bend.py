"""Reproduce the Gulf clock sensitivity test with Python 3.9+."""
from bisect import bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from math import ceil, floor, isfinite
from statistics import mean
import sys


def load(path):
    digest = sha256()
    data = {b'"sw02_239a"': {}, b'"sw02_239b"': {}}
    with open(path, 'rb') as f:
        for line in f:
            digest.update(line)
            if b'sw02_239' in line:
                _, t, tag, z = line.split()
                if z == b'NA':
                    assert tag == b'"sw02_239a"' and float(t) > 44540
                    if '--keep-time' in sys.argv:
                        data[tag][float(t)] = None
                    continue
                data[tag].setdefault(float(t), float(z))
    if digest.hexdigest() != '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2':
        raise ValueError('S429C version mismatch')
    for marks in data.values():
        assert all(isfinite(t) and (z is None or isfinite(z)) for t, z in marks.items())
    return data.values()


def depths(t, times, marks):
    out = []
    for end in (t-10, t-5, t):
        i = bisect_right(times, end)
        if not i or times[i-1] < end-2:
            return None
        out.append(marks[times[i-1]])
    return out


def bend(z):
    return abs(z[2] - 2*z[1] + z[0])


def match(history):
    unused = set(history)
    for t, row in history.items():
        if t not in unused:
            continue
        unused.remove(t)
        candidates = []
        for u in sorted(unused):
            if u > t+240:
                break
            diffs = [abs(x-y)/limit for x, y, limit in zip(row, history[u], (75, 5, 10))]
            if max(diffs) <= 1:
                candidates.append((sum(diffs), u))
        if candidates:
            _, u = min(candidates)
            unused.remove(u)
            yield t, u


def cue(times, t):
    i, j, k = (bisect_right(times, t+h) for h in (-10, -5, 0))
    return k-j > j-i if min(j-i, k-j) >= 3 else None


def summary(rows):
    if not rows:
        return
    print(len(rows), 'clocks')
    for key in ('n', 'adjusted', 'raw', 'prior', 'low', 'high'):
        vals = [r[key] for r in rows.values()]
        print(key, min(vals), max(vals), 'positive', sum(v > 0 for v in vals),
              'ties', vals.count(0))
    print('both positive', sum(r['adjusted'] > 0 and r['raw'] > 0 for r in rows.values()))


def main(path):
    a, b = load(path)
    A, B = sorted(a), sorted(b)
    history, prior, future = {}, {}, {}
    ticks = range(20*ceil(B[0]/20), floor(B[-1])+1, 20)
    for t in ticks:
        z = depths(t, B, b)
        count = bisect_right(B, t) - bisect_right(B, t-10)
        if z and count >= 3:
            history[t] = z[-1], z[-1]-z[0], count
            prior[t] = bend(z)
            assert depths(t, B[:bisect_right(B, t)], b) == z
    pairs = list(match(history))
    for t in history:
        z = depths(t+10, B, b)
        if z:
            future[t] = bend(z)
    print(len(A), len(B), 'ticks/history/pairs/followup', len(ticks), len(history),
          len(pairs), len(future))
    offsets = range(ceil(A[0]-B[-1]), floor(A[-1]-B[0])+1)
    # A bin ending after the last mark can still contain three marks.
    stop = ceil(A[-1]) if '--clip-cues' in sys.argv else floor(A[-1]+5)
    cues = {t: cue(A, t) for t in range(floor(A[0]), stop+1)}
    if '--clip-cues' not in sys.argv:
        for t in range(ceil(A[-1]), stop+2):
            assert cues.get(t) == cue(A, t)
    for d in (136, 18304, 25078, 25080):
        for t in history:
            assert cue(A[:bisect_right(A, t+d)], t+d) == cues.get(t+d)
    groups = defaultdict(list)
    rows = {}
    counts = [Counter() for _ in range(2)]
    for d in offsets:
        stats = Counter()
        kept = {}
        for t, u in pairs:
            x, y = cues.get(t+d), cues.get(u+d)
            if None in (x, y):
                stats['no cue'] += 1
            elif x == y:
                stats['same'] += 1
            else:
                r, s = (t, u) if x else (u, t)
                stats['missing rise'] += r not in future
                stats['missing other'] += s not in future
                if r in future and s in future:
                    kept[t, u] = r, s
        n = len(kept)
        stats['kept'] = n
        if n < 10:
            stats['few'] += 1
        elif max(u for t, u in kept) - min(t for t, u in kept) < 600:
            stats['short'] += 1
        else:
            groups[tuple(kept)].append(d)
            raw = [future[r]-future[s] for r, s in kept.values()]
            pre = [prior[r]-prior[s] for r, s in kept.values()]
            delta = [x-y for x, y in zip(raw, pre)]
            leave = [(sum(delta)-x)/(n-1) for x in delta]
            rows[d] = dict(n=n, adjusted=mean(delta), raw=mean(raw), prior=mean(pre),
                           low=min(leave), high=max(leave))
        counts[0].update(stats)
        if abs(d-25080) <= 60:
            counts[1].update(stats)
        if d in (25078, 25080):
            print(d, stats, rows.get(d), kept)
    print(offsets, counts)
    summary(rows)
    print('nested')
    summary({d:r for d,r in rows.items() if 0 <= d and A[0] <= B[0]+d and B[-1]+d <= A[-1]})
    print('minute')
    summary({d:r for d,r in rows.items() if abs(d-25080) <= 60})
    mixed = [(ids, ds) for ids, ds in groups.items()
             if min(rows[d]['adjusted'] for d in ds) < 0 < max(rows[d]['adjusted'] for d in ds)]
    print('groups/mixed', len(groups), len(mixed))
    if mixed:
        ids, ds = mixed[0]
        d = next(k for k in ds if rows[k]['adjusted'])
        e = next(k for k in ds if rows[k]['adjusted']*rows[d]['adjusted'] < 0)
        print(d, rows[d], e, rows[e], ids)
        print('flip', next(p for p in ids if cues[p[0]+d] != cues[p[0]+e]))


if __name__ == '__main__':
    main(sys.argv[1])
