"""Run with the path to S429C clall.txt."""
import hashlib
import math
import sys
from bisect import bisect_right
from collections import Counter
from decimal import Decimal
from statistics import mean

U = 1000000
PAIRS = [('197a', '197b', 4644), ('206a', '206c', 4423)]
DIGEST = '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'


def load(path):
    tags = {f'"sw03_{k}"'.encode(): {} for a, b, _ in PAIRS for k in (a, b)}
    counts = Counter()
    digest = hashlib.sha256()
    with open(path, 'rb') as f:
        for line in f:
            digest.update(line)
            if b'"sw03_' in line:
                _, t, k, z = line.split()
                if k in tags:
                    counts[k] += 1
                    tags[k].setdefault(round(Decimal(t.decode()) * U),
                                       float(z) if z != b'NA' else math.nan)
    if digest.hexdigest() != DIGEST:
        raise ValueError('Wrong S429C version')
    streams = {}
    for k, depths in tags.items():
        name = k.decode()[-5:-1]
        times = sorted(depths)
        streams[name] = times, [depths[t] for t in times]
        print(name, counts[k], len(times), 'first/last minute bins',
              times[0] // (60*U), times[-1] // (60*U))
    return streams


def depth(stream, t, coarse):
    times, z = stream
    i = bisect_right(times, t) - 1
    if i < 0 or t - times[i] > 2*U or not math.isfinite(z[i]):
        return None
    return round(z[i]) if coarse else z[i]


def history(stream, t, coarse):
    z = [depth(stream, t-i*U, coarse) for i in (30, 20, 10, 0)]
    if None in z or z[-1] < 100:
        return 'depth'
    times = stream[0]
    spreads = []
    for end in (t-10*U, t):
        marks = times[bisect_right(times, end-10*U):bisect_right(times, end)]
        if len(marks) < 4:
            return 'marks'
        gaps = [y-x for x, y in zip(marks, marks[1:])]
        spreads.append(max(gaps)-min(gaps))
    return z[-1], abs(z[-2]-z[-3]), abs(z[-1]-z[-2]), spreads[1] > spreads[0]


def decisions(data, a, b, shift, mode):
    counts = Counter()
    pred = {}
    rows = []
    coarse = mode == 'rounded'
    for tick in range(3, data[b][0][-1] // (10*U)+1):
        t = tick*10*U
        B = history(data[b], t, coarse)
        A = history(data[a], t+shift*U, coarse)
        if isinstance(B, str) or isinstance(A, str):
            counts['B_'+B if isinstance(B, str) else 'A_'+A] += 1
            continue
        z, v, w, own = B
        if mode == 'steady' and w < v:
            counts['slowing'] += 1
            continue
        cue = A[-1]
        h = (v+3*w)/4
        s = .9*h+.1*A[2]
        pred[b, tick] = (cue, h, s)
        end = depth(data[b], t+10*U, coarse)
        if end is None:
            counts['missing_'+str(int(cue))] += 1
            continue
        rows.append((tick, cue, own, w-v, h, s, abs(end-z)))
    scored = []
    for i, (tick, cue, own, delta, h, s, y) in enumerate(rows):
        flags = [cue, own, True, rows[i-1][1], rows[(i+1) % len(rows)][1]]
        forecasts = [h, s] + [.8*s if f else s for f in flags]
        errors = [abs(x-y) for x in forecasts]
        scored.append((b, tick, cue, delta, errors, y, s))
    return pred, scored, counts


def summary(rows):
    return [mean(col) for col in zip(*(r[4] for r in rows))]


def report(data):
    print('B grid exclusions in order B depth/marks then A depth/marks, missing by cue')
    print('mode, date, new/lost/flipped vs nominal, n0 n1, prior delta0 delta1,'
          ' MAE H S cue own always prior next')
    nominal = []
    for a, b, offset in PAIRS:
        base = {}
        for mode in [0, -60, -1, 1, 60] + ([499] if a == '197a' else []) + ['steady', 'rounded']:
            d = offset + (mode if isinstance(mode, int) else 0)
            pred, rows, losses = {}, [], Counter()
            for x, y, shift in [(a, b, d), (b, a, -d)]:
                p, r, c = decisions(data, x, y, shift, mode)
                pred.update(p)
                rows.extend(r)
                losses.update(c)
                if mode == 0:
                    print(y, len(p)+sum(c.values())-sum(v for k,v in c.items()
                          if k.startswith('missing')), dict(c), 'scored', len(r),
                          'triggered', sum(t[2] for t in r))
                    # Remove all later marks on each clock and replay both histories.
                    for (_, tick), (cue, h, shared) in p.items():
                        for k, delta in [(x, shift), (y, 0)]:
                            t = (10*tick + delta)*U
                            stream = data[k]
                            n = bisect_right(stream[0], t)
                            prefix = tuple(v[:n] for v in stream)
                            assert history(prefix, t, False) == history(stream, t, False)
                    misses = [t for t in r if t[4][2] > t[4][1]]
                    if misses:
                        worst = max(misses, key=lambda t: t[4][2]-t[4][1])
                        print('worse/equal/better', len(misses),
                              sum(t[4][2] == t[4][1] for t in r if t[2]),
                              sum(t[4][2] < t[4][1] for t in r),
                              'worst tick, outcome, shared', worst[1], *map(
                                  lambda x: round(x, 4), worst[5:]))
            if mode == 0:
                base = pred
                nominal.append(summary(rows))
            groups = [[r[3] for r in rows if r[2] == f] for f in (False, True)]
            if mode in (-1, 1):
                flips = sorted(k for k in pred.keys() & base.keys() if pred[k][0] != base[k][0])
                print('first changed flag B,tick,old,new', flips[0], base[flips[0]][0], pred[flips[0]][0])
            print(mode, a[:3], len(pred.keys()-base.keys()), len(base.keys()-pred.keys()),
                  sum(pred[k][0] != base[k][0] for k in pred.keys() & base.keys()),
                  *map(len, groups), *(f'{x:.6f}' for x in
                  [*map(mean, groups), *summary(rows)]),
                  'missing', losses['missing_0'], losses['missing_1'])
    print('equal dates', *(f'{mean(x):.6f}' for x in zip(*nominal)))


if __name__ == '__main__':
    report(load(sys.argv[1]))
