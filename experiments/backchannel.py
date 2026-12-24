"""T02. Brief intervening prefixes and preservation of the first role’s rhythm."""
import csv
import hashlib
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
others = defaultdict(list)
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
        if int(r['Whale']) == 1:
            views[tag[:3], len(gaps[i])].append((tag, i))
            if tag in tags:
                calls[rec].append(i)
        elif tag in tags:
            others[rec].append((times[i][0], i))

bad = {i for group in views.values() for tag, i in group for alt, j in group
       if tag != alt and len(gaps[i]) >= 3
       and all(abs(x-y) < 2000000 for x, y in zip(gaps[i], gaps[j]))}


def repeat(i, j):
    return int(len(gaps[i]) == len(gaps[j]) and all(
        100*max(x, y) <= 115*min(x, y) for x, y in zip(gaps[i], gaps[j])))


complete = sys.argv[2:] == ['--complete']
counts = Counter()
audit = Counter()
cases = []
for rec, seq in calls.items():
    seq.sort(key=lambda i: times[i][0])
    for p, b, n in zip(seq, seq[1:], seq[2:]):
        start, end = times[b][0], times[b][-1]
        if min(len(gaps[i]) for i in (p, b, n)) < 3:
            counts['short history or target'] += 1
            continue
        if start-times[p][0] > 8*10**9:
            counts['distant history'] += 1
            continue
        if times[n][0]-start > 8*10**9:
            counts['late return'] += 1
            continue
        if times[p][-1] >= start or end >= times[n][0]:
            counts['self'] += 1
            continue
        if bad.intersection((p, b, n)):
            counts['disputed'] += 1
            continue
        entries = sorted((t, i) for t, i in others[rec] if start < t < times[n][0])
        if not entries or (len(entries) > 1 and entries[1][0] == entries[0][0]):
            counts['no unique entry'] += 1
            continue
        t, a = entries[0]
        now = times[a][-1] if complete else t + 600000000
        if times[n][0] <= now:
            counts['already returned'] += 1
            continue
        prefix = [x for x in times[a] if x <= now]
        k = len(prefix)
        if k not in (3, 4, 5):
            counts['other count'] += 1
            continue
        if min(abs(x-y) for x in prefix for y in times[b]) <= 2000000:
            counts['close marks'] += 1
            continue
        g = gaps[a][:k-1]
        regular = 2*max(g) <= 3*min(g)
        case = (rec, k, repeat(b, n), repeat(b, p), regular, t > end)
        if k < 5:
            audit[regular, len(times[a]) > k, case[2]] += 1
        cases.append(case)
        print('case', rec, p, b, a, n, *case[1:])

print('regular, continued, repeat', audit)
print('records', len(calls), 'B rows', sum(map(len, calls.values())),
      'first', len(calls), 'last after first', sum(len(v) > 1 for v in calls.values()), counts)
print('scored recordings', len({c[0] for c in cases}))
for mode in ('all', 'regular', 'after', 'recording'):
    sample = [c for c in cases if (mode != 'regular' or c[4]) and (mode != 'after' or c[5])]
    contrasts = []
    units = sorted({c[0] for c in cases}) if mode == 'recording' else tags
    for unit in units + ['pooled']:
        groups = [[c for c in sample if (c[1] < 5) == short and unit in (c[0], c[0][2:6], 'pooled')]
                  for short in (True, False)]
        if mode != 'recording' or all(groups):
            print(mode, unit, *[(len(g), sum(c[2] for c in g), sum(c[3] for c in g)) for g in groups])
        if all(groups) and unit != 'pooled':
            a, b = groups
            forward, prior = [mean(c[k] for c in a)-mean(c[k] for c in b) for k in (2, 3)]
            contrasts.append((forward, prior, forward-prior))
    if contrasts:
        print(mode, 'means', *map(mean, zip(*contrasts)))
    if len(contrasts) > 1:
        print(mode, 'omit', [mean(c[2] for c in contrasts if c is not row) for row in contrasts])
