"""T02. Forecast two interleaved pairs from earlier role starts."""
import csv
import hashlib
import random
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import accumulate
from pathlib import Path
from statistics import mean

tags = '106a 114b 119b 061b 078a 085a 090b'.split()
path = Path(sys.argv[1])
if hashlib.sha256(path.read_bytes()).hexdigest() != '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2':
    raise ValueError('Expected S01 dialogue CSV')


def ticks(x):
    return int(Decimal(x) * 10**9)


calls = defaultdict(list)
role = {}
views = defaultdict(list)
times, gaps = {}, {}
with path.open() as stream:
    for i, r in enumerate(csv.DictReader(stream), 2):
        rec = r['REC']
        tag = rec[2:6]
        if tag[:3] not in {t[:3] for t in tags}:
            continue
        gaps[i] = [ticks(r[f'ICI{k}']) for k in range(1, int(r['nClicks']))]
        times[i] = list(accumulate(gaps[i], initial=ticks(r['TsTo'])))
        role[i] = int(r["Whale"])
        if int(r['Whale']) == 1:
            views[tag[:3], len(gaps[i])].append((tag, i))
        if tag in tags:
            calls[rec].append(i)

bad = {i for group in views.values() for tag, i in group for alt, j in group
       if tag != alt and len(gaps[i]) >= 3
       and all(abs(x-y) < 2000000 for x, y in zip(gaps[i], gaps[j]))}


second = 10**9
rng = random.Random(278)
counts = Counter()
records = []


def build_windows(t, stats):
    stats['insufficient history or followup'] += min(19, len(t))
    windows = []
    for i in range(16, len(t)-3):
        if len(set(t[i-16:i+4])) < 20:
            stats['ties'] += 1
        elif t[i-1]-t[i-16] > 60*second:
            stats['long history'] += 1
        else:
            links = [j for j in range(i-16, i-2) if t[j+2]-t[j] <= 8*second]
            windows.append((i, links, t[i+3]-t[i-1] <= 8*second))
    return windows


for rec, seq in sorted(calls.items()):
    seq.sort(key=lambda i: times[i][0])
    t = [times[i][0] for i in seq]
    windows = build_windows(t, counts)
    if len(seq) >= 20:
        records.append((rec, seq, [role[j] for j in seq], windows))


def pair(a, b):
    return min(a, b), max(a, b)


def forecast(r, i, links):
    voices = list(dict.fromkeys(reversed(r[i-16:i])))[:4]
    if len(voices) < 4:
        return 'few roles'
    f = Counter(pair(r[j], r[j+2]) for j in links if len(set(r[j:j+3])) == 3)
    a, b, c, d = voices
    ranks = []
    for x, y, z in ((b, c, d), (c, b, d), (d, b, c)):
        p, q = pair(a, x), pair(y, z)
        ranks.append(((min(f[p], f[q]), f[p]+f[q]), {p, q}))
    ranks.sort(key=lambda item: item[0], reverse=True)
    if not ranks[0][0][0]:
        return 'unsupported'
    if ranks[0][0] == ranks[1][0]:
        return 'ambiguous'
    return ranks[0][1]


def score(shuffle=False, rotate=False):
    results = defaultdict(list)
    for rec, seq, roles, windows in records:
        r = roles.copy()
        if rotate:
            origin = times[seq[0]][0]
            period = times[seq[-1]][0] - origin + 1
            offsets = {v: rng.randrange(period) for v in sorted(set(r))}
            shifted = sorted(((times[x][0]-origin+offsets[v]) % period, v)
                             for x, v in zip(seq, r))
            windows = build_windows([x for x, v in shifted], Counter())
            r = [v for x, v in shifted]
        elif shuffle and windows:
            for j in range(0, len(r), 8):
                block = r[j:j+8]
                rng.shuffle(block)
                r[j:j+8] = block
        free = 0
        runs = []
        for i, links, timely in windows:
            prediction = forecast(r, i, links)
            if isinstance(prediction, str):
                if not shuffle:
                    counts[prediction] += 1
                continue
            target = r[i:i+4]
            reason = None
            if not timely:
                reason = 'late'
            elif set(target) != set().union(*prediction):
                reason = 'different quartet'
            if reason:
                if not shuffle:
                    counts[reason] += 1
                continue
            hit = int(pair(target[0], target[2]) in prediction)
            results['all', rec[2:6]].append(hit)
            if not shuffle:
                if hit:
                    if runs and runs[-1][-1]+1 == i:
                        runs[-1].append(i)
                    else:
                        runs.append([i])
                counts["hits and misses"] += 1
                keep = i >= free
                if keep:
                    free = i+4
                    results['disjoint', rec[2:6]].append(hit)
                if not bad.intersection(seq):
                    results['clean', rec[2:6]].append(hit)
                print('case', rec, seq[i:i+4], target, sorted(prediction), hit, keep)
        for run in runs:
            rows = seq[run[0]:run[-1]+4]
            order = [role[x] for x in rows]
            span = (times[rows[-1]][0]-times[rows[0]][0])/second
            print('run', rec, rows, order, span, order[4:] == order[:-4])
    for mode in ('all', 'disjoint', 'clean'):
        groups = [results[mode, tag] for tag in tags]
        rates = [mean(g) for g in groups if g]
        if shuffle:
            return len(rates), sum(map(len, groups)), mean(rates) if rates else None
        print(mode, [(sum(g), len(g)) for g in groups], mean(rates) if rates else None)
        if len(rates) > 1:
            print('omit', [mean(rates[:i]+rates[i+1:]) for i in range(len(rates))])
    return [mean(results['all', tag]) for tag in tags if results['all', tag]]


observed = score()
print(counts)
draws = [score(True) for _ in range(999)]
valid = [v for _, _, v in draws if v is not None]
print('dates', Counter(d for d, _, _ in draws), 'mean cases', mean(n for _, n, _ in draws))
if valid and observed:
    print('null mean', mean(valid), 'upper tail',
          (1+sum(v >= mean(observed) for v in valid))/(1+len(valid)))
print('draws reaching observed coverage', sum(n >= counts['hits and misses'] for _, n, _ in draws))

rng.seed(282)
rotations = [score(True, True) for _ in range(999)]
print('rotation mean cases', mean(n for _, n, _ in rotations),
      'reaching observed', sum(n >= counts['hits and misses'] for _, n, _ in rotations))
