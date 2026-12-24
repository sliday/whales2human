"""T02. Chronological mapping from caller openings to subsequent roles."""
import csv
import hashlib
import math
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


counts = Counter()
cases = []
for rec, seq in calls.items():
    seq.sort(key=lambda i: times[i][0])
    start = {i: times[i][0] for i in seq}
    multiplicity = Counter(start.values())
    history = defaultdict(list)
    for pos, i in enumerate(seq):
        a = role[i]
        t = start[i]
        if len(gaps[i]) < 2:
            counts['short'] += 1
            continue
        now = times[i][2]
        j = seq[pos+1] if pos+1 < len(seq) else None
        if multiplicity[t] > 1 or (j and start[j] <= now):
            counts['already started or tied'] += 1
            continue
        if not j or start[j]-now > 8*10**9:
            outcome = 'no timely mark'
        elif multiplicity[start[j]] > 1:
            outcome = 'tied target'
        elif role[j] == a:
            outcome = 'caller again'
        else:
            outcome = 'other'
            history[a].append((i, j))

        candidates = {}
        for r in reversed(seq[:pos]):
            if t-start[r] > 30*10**9 or len(candidates) == 2:
                break
            if role[r] != a:
                candidates.setdefault(role[r], r)
        if len(candidates) < 2 or any(multiplicity[start[r]] > 1 for r in candidates.values()):
            counts['no unique pair'] += 1
            continue
        past = [(u, v) for u, v in history[a] if start[v] < t and role[v] in candidates]
        freq = Counter(role[v] for u, v in past)
        if len(freq) < 2:
            counts['no two-sided history'] += 1
            continue
        if outcome != 'other' or role[j] not in candidates:
            counts['outsider' if outcome == 'other' else outcome] += 1
            continue

        def distance(pair):
            u = pair[0]
            return sum(abs(math.log(gaps[i][k]/gaps[u][k])) for k in (0, 1)), -start[u]

        u, v = min(past, key=distance)
        nearest = role[v]
        recent = next(iter(candidates))
        latest = role[past[-1][1]]
        frequent = max(candidates, key=lambda x: (freq[x], x == latest))
        reverse = next(x for x in candidates if x != nearest)
        predictions = (nearest, recent, latest, frequent, reverse)
        used = {i, j, *candidates.values()} | {x for pair in past for x in pair}
        clean = not bad.intersection(used)
        print('case', rec, i, j, u, v, a, role[j], *predictions, clean)
        cases.append((rec, a, clean, [int(x == role[j]) for x in predictions], start[j]-now))

print('total', sum(map(len, calls.values())), counts, 'scored', len(cases))
for mode in ('all', 'wearer', 'clean', 'delayed'):
    sample = [c for c in cases if mode == 'all' or
              (mode == 'wearer' and c[1] == 1) or (mode == 'clean' and c[2]) or
              (mode == 'delayed' and c[4] > 100000000)]
    print(mode, 'records', Counter(c[0] for c in sample))
    days = []
    for tag in tags + ['pooled']:
        rows = [c[3] for c in sample if tag in (c[0][2:6], 'pooled')]
        print(mode, tag, len(rows), *map(sum, zip(*rows)))
        if rows and tag != 'pooled':
            days.append(list(map(mean, zip(*rows))))
    if days:
        print(mode, 'means', *map(mean, zip(*days)))
    if len(days) > 1:
        gains = [d[0]-d[1] for d in days]
        print(mode, 'gain', mean(gains), 'omit',
              [mean(gains[:i]+gains[i+1:]) for i in range(len(days))])
