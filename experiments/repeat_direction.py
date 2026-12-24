"""T02. Compare repeat rates forward and backward in annotated triples."""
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


counts = Counter()
cases = []
for rec, seq in calls.items():
    seq.sort(key=lambda i: times[i][0])
    used = set()
    for p, b, n in zip(seq, seq[1:], seq[2:]):
        start, end = times[b][0], times[b][-1]
        if min(len(gaps[i]) for i in (p, b, n)) < 3:
            counts['short'] += 1
        elif max(start-times[p][0], times[n][0]-start) > 8*10**9:
            counts['distant'] += 1
        elif times[p][-1] >= start or end >= times[n][0]:
            counts['self'] += 1
        elif bad.intersection((p, b, n)):
            counts['disputed'] += 1
        else:
            entries = sorted((t, i) for t, i in others[rec] if start < t < times[n][0])
            if not entries or entries[0][0] > 2*end-start:
                counts['outside'] += 1
                continue
            t, a = entries[0]
            if (len(entries) > 1 and entries[1][0] == t) or min(abs(t-x) for x in times[b]) <= 2000000:
                counts['ambiguous'] += 1
                continue
            lines = {p, b, a, n}
            keep = used.isdisjoint(lines)
            if keep:
                used.update(lines)
            middle = end-start <= 4*(t-start) <= 3*(end-start)
            case = (rec[2:6], int(t < end), repeat(b, n), repeat(b, p), middle, keep)
            cases.append(case)
            print('case', rec, p, b, a, n, *case[1:])

print('records', len(calls), 'B rows', sum(map(len, calls.values())),
      'boundary rows', sum(min(2, len(v)) for v in calls.values()), counts)
for mode in ('all', 'middle', 'disjoint'):
    sample = [c for c in cases if mode == 'all' or
              (mode == 'middle' and (not c[1] or c[4])) or (mode == 'disjoint' and c[5])]
    contrasts = []
    for tag in tags + ['pooled']:
        groups = [[c for c in sample if c[1] == group and tag in (c[0], 'pooled')]
                  for group in (1, 0)]
        print(mode, tag, *[(len(g), sum(c[2] for c in g), sum(c[3] for c in g)) for g in groups])
        if all(groups) and tag != 'pooled':
            a, b = groups
            forward, prior = [mean(c[k] for c in a)-mean(c[k] for c in b) for k in (2, 3)]
            contrasts.append((forward, prior, forward-prior))
    if contrasts:
        print(mode, 'means', *map(mean, zip(*contrasts)))
    if len(contrasts) > 1:
        print(mode, 'omit', [mean(c[2] for c in contrasts if c is not row) for row in contrasts])
