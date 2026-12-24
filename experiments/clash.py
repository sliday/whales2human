"""T02. All clocks in milliseconds. Input is S01 sperm-whale-dialogues.csv."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from itertools import accumulate
from pathlib import Path
from statistics import mean

tags = '106a 114b 119b 061b 078a 085a 090b'.split()
path = Path(sys.argv[1])
if hashlib.sha256(path.read_bytes()).hexdigest() != '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2':
    raise ValueError('Expected S01 dialogue CSV')

wearers = defaultdict(list)
cues = defaultdict(list)
gaps = {}
views = defaultdict(list)
with path.open() as stream:
    for i, row in enumerate(csv.DictReader(stream), 2):
        rec = row['REC']
        tag = rec[2:6]
        if tag[:3] not in {t[:3] for t in tags}:
            continue
        t = 1000 * float(row['TsTo'])
        g = [1000 * float(row[f'ICI{k}']) for k in range(1, int(row['nClicks']))]
        assert all(x > 0 for x in g)
        gaps[i] = g
        if int(row['Whale']) == 1:
            if len(g) >= 3:
                views[tag[:3], len(g)].append((tag, i))
            if tag in tags:
                wearers[rec].append((t, i))
        elif tag in tags:
            for k, now in enumerate(accumulate(g[:4], initial=t)):
                if k and 60 <= g[k-1] <= 350:
                    cues[rec].append((now, i, k+1, g[k-1]))

disputed = set()
for group in views.values():
    for tag, i in group:
        for other, j in group:
            if tag != other and max(abs(x-y) for x, y in zip(gaps[i], gaps[j])) < 2:
                disputed.add(i)

counts = Counter()
cases = []
for rec, starts in wearers.items():
    starts.sort()
    for idx in range(1, len(starts)):
        before, u = starts[idx-1]
        last, v = starts[idx]
        if not 1000 <= last-before <= 8000:
            counts['period'] += 1
            continue
        due = 2*last-before
        end, w = starts[idx+1] if idx+1 < len(starts) else (float('inf'), None)
        first = min((c for c in cues[rec] if last < c[0] < end
                     and 50 <= due-c[0] <= 400 and abs(c[0]+c[3]-due) <= 50),
                    default=None)
        if not first:
            counts['no trigger'] += 1
            continue
        now, a, k, gap = first
        if end-last > 8000:
            counts['censored'] += 1
            print('censored', rec, u, v, a, k)
            continue
        residual = end-due
        losses = [abs(residual-shift) for shift in (0, gap/2, -gap/2, 75)]
        ambiguous = bool({u, v, w} & disputed)
        actual = gaps[a][k-1] if len(gaps[a]) >= k else None
        print('case', rec, u, v, w, a, k, round(due-now, 3), round(gap, 3),
              round(residual, 3), ambiguous, actual, *map(lambda x: round(x, 3), losses))
        cases.append((rec, ambiguous, losses))

print('records', len(wearers), 'B rows', sum(map(len, wearers.values())), counts)
for clean in (False, True):
    days = []
    for tag in tags:
        rows = [loss for rec, bad, loss in cases if rec[2:6] == tag and not (clean and bad)]
        if rows:
            days.append(list(map(mean, zip(*rows))))
            print(tag, len(rows), *days[-1])
        else:
            print(tag, 0)
    if days:
        print('clean', clean, 'means', *map(mean, zip(*days)))
    if len(days) > 1:
        for j in (0, 2, 3):
            gain = [d[j]-d[1] for d in days]
            jack = [mean(gain[:i]+gain[i+1:]) for i in range(len(days))]
            print('gain vs', j, mean(gain), min(jack), max(jack))
