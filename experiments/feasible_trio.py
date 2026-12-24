"""Enumerate orders compatible with three simultaneous interval changes."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from itertools import permutations
from pathlib import Path
from statistics import mean

path = Path(sys.argv[1])
if hashlib.sha256(path.read_bytes()).hexdigest() != '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2':
    raise ValueError('Expected S01 dialogue CSV')
tags = '106a 114b 119b 061b 078a 085a 090b'.split()
calls = defaultdict(list)
ends = {}
audit = defaultdict(list)
with path.open() as stream:
    for line, row in enumerate(csv.DictReader(stream), 2):
        if row['REC'][2:6] in tags:
            ends[line] = Decimal(row['TsTo']) + sum(
                Decimal(row[f'ICI{k}']) for k in range(1, int(row['nClicks'])))
            calls[row['REC']].append((Decimal(row['TsTo']), line, int(row['Whale'])))

abc = (0, 1, 2)
counts = Counter()
events = []
for rec, seq in sorted(calls.items()):
    t, lines, roles = zip(*sorted(seq))
    freq = Counter(t)
    previous = {}
    free = 0
    counts['before third'] += min(2, len(t))
    for j in range(len(t)-2):
        if j:
            previous[roles[j-1]] = j-1
        trio = roles[j:j+3]
        if len(set(trio)) < 3 or t[j+2]-t[j] > 10:
            counts['not a timely trio'] += 1
            continue
        if any(r not in previous or t[j+k]-t[previous[r]] > 30 or
               freq[t[previous[r]]] > 1 or freq[t[j+k]] > 1 for k, r in enumerate(trio)):
            counts['history or ties'] += 1
            continue
        due = [2*t[j+k]-t[previous[r]] for k, r in enumerate(trio)]
        clock = tuple(sorted(abc, key=due.__getitem__))
        later = t[j+3:j+6]
        if len(later) < 3 or later[-1]-t[j+2] > 10 or any(freq[x] > 1 for x in later):
            counts['unscored followup'] += 1
            continue
        if set(roles[j+3:j+6]) != set(trio):
            counts['composition miss'] += 1
            continue
        actual = tuple(trio.index(r) for r in roles[j+3:j+6])

        def direction(order):
            if all(x < due[r] for x, r in zip(later, order)):
                return 'faster'
            if all(x > due[r] for x, r in zip(later, order)):
                return 'slower'
            return 'mixed'

        kind = direction(actual)
        options = [p for p in permutations(abc) if direction(p) == kind]
        common = kind != 'mixed'
        keep = common and j >= free
        if keep:
            free = j+6
        clear = all(t[i+1]-t[i] > Decimal('.020') for i in range(j, j+5))
        expected = Fraction(int(abc in options), len(options))
        if common:
            allowed = [p for p in options if all(
                x > ends[lines[j+r]] for x, r in zip(later, p))]
            if actual in allowed:
                audit[rec].append((int(actual == abc), Fraction(int(abc in allowed), len(allowed))))
            else:
                print('overlap', lines[j])
        events.append((rec, kind, int(actual == abc), int(actual == clock), expected, keep, clear))
        print('case', rec, *lines[j:j+6], kind, actual, clock, len(options), expected, keep, clear)

print('excluded', counts)
for kind in ('faster', 'slower', 'mixed', 'common', 'disjoint', 'clear'):
    sample = [e for e in events if e[1] == kind or
              (e[1] != 'mixed' and (kind == 'common' or
               (kind == 'disjoint' and e[5]) or (kind == 'clear' and e[6])))]
    excess = []
    for tag in tags + ['pooled']:
        rows = [e for e in sample if tag in (e[0][2:6], 'pooled')]
        if not rows:
            continue
        hits = sum(e[2] for e in rows)
        exp = sum(e[4] for e in rows)
        print(kind, tag, len(rows), hits, sum(e[3] for e in rows), exp,
              Counter(e[4] for e in rows))
        if tag != 'pooled':
            excess.append((hits-exp)/len(rows))
    if excess:
        print(kind, 'mean excess', float(mean(excess)))
    if len(excess) > 1:
        print(kind, 'omit', [float(mean(excess[:i]+excess[i+1:])) for i in range(len(excess))])

for rec in sorted(audit):
    rest = [x-y for name, group in audit.items() if name != rec for x, y in group]
    print('audit', rec, len(audit[rec]), *map(sum, zip(*audit[rec])),
          'omit', float(mean(rest)) if rest else None)
