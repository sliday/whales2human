"""Forecast annotated continuation. Run with the pinned S01 dialogue CSV."""
import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from itertools import accumulate
from pathlib import Path
from statistics import mean, pstdev

tags = '106a 114b 119b 061b 078a 085a 090b'.split()
path = Path(sys.argv[1])
if hashlib.sha256(path.read_bytes()).hexdigest() != '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2':
    raise ValueError('Expected S01 dialogue CSV')


def ticks(value):
    return round(float(value) * 1e9)


records = defaultdict(list)
views = defaultdict(list)
days = {tag[:3] for tag in tags}
with path.open() as stream:
    for line, row in enumerate(csv.DictReader(stream), 2):
        tag = row['REC'][2:6]
        if tag[:3] in days:
            n = int(row['nClicks'])
            gaps = [ticks(row[f'ICI{i}']) for i in range(1, n)]
            if int(row['Whale']) == 1 and n >= 4:
                views[tag[:3], n].append((tag, line, gaps))
            if tag not in tags:
                continue
            assert all(g > 0 for g in gaps)
            records[row['REC']].append((ticks(row['TsTo']), line, int(row['Whale']), gaps))

counts = Counter()
events = []
for rec, rows in records.items():
    for start, b, role, gaps in rows:
        if role != 1:
            continue
        if len(gaps) < 3:
            counts['short'] += 1
            continue
        prefix = list(accumulate(gaps[:3], initial=start))
        now = prefix[-1]
        other = max((r for r in rows if r[2] != 1 and 0 < now-r[0] <= 10**9),
                    default=None)
        if not other:
            counts['absent'] += 1
            continue
        t, a, _, ag = other
        if not ag or t + ag[0] >= now:
            counts['unavailable'] += 1
            continue
        close = min(abs(x-y) for x in prefix for y in (t, t+ag[0])) <= 2000000
        features = [math.log(g) for g in gaps[:3]] + [(now-t)/1e9]
        events.append((rec, now, b, a, features, int(len(gaps) >= 5), ag[0] < 150000000, close))

print(counts, len(events))


def score(clean, excluded=()):
    sample = sorted(e for e in events if e[2] not in excluded and not (clean and e[-1]))
    groups = defaultdict(list)
    for e in sample:
        groups[e[0]].append(e)
    shifted = {e[2]: group[i-1][6] for group in groups.values() for i, e in enumerate(group)}
    print('clean', clean, 'recordings', len(groups), 'A rows', len({e[3] for e in sample}),
          'changed cues', sum(shifted[e[2]] != e[6] for e in sample))
    losses = []
    for tag in tags:
        train = [e for e in sample if e[0][2:6] != tag]
        test = [e for e in sample if e[0][2:6] == tag]
        if not test:
            print(tag, 0)
            continue
        assert len(train) >= 15 and len({e[5] for e in train}) == 2
        scale = list(map(pstdev, zip(*(e[4] for e in train))))
        day = []
        for rec, _, b, a, x, y, fast, _ in test:
            def distance(e):
                return sum(((u-v)/s)**2 for u, v, s in zip(x, e[4], scale)), e[2]
            p = mean(e[5] for e in sorted(train, key=distance)[:15])
            predictions = [p] + [min(1, max(0, p + (.1 if cue else -.1)))
                                 for cue in (fast, shifted[b])]
            day.append([(q-y)**2 for q in predictions])
            print('case', rec, b, a, y, *[round(q, 4) for q in predictions])
        losses.append(list(map(mean, zip(*day))))
        print(tag, len(test), sum(e[5] for e in test), *losses[-1])
    print('means', *map(mean, zip(*losses)))
    for j in (0, 2):
        gains = [row[j]-row[1] for row in losses]
        omitted = [mean(gains[:i]+gains[i+1:]) for i in range(len(gains))]
        print('gain', mean(gains), min(omitted), max(omitted))


score(False)
score(True)


# Scan alternate views before selecting training, evaluation and rotation rows.
excluded = set()
by_line = {line: gaps for rows in records.values() for _, line, _, gaps in rows}
for rec, _, b, *_ in events:
    tag = rec[2:6]
    for alt, line, other in views[tag[:3], len(by_line[b])+1]:
        if alt == tag:
            continue
        delta = max(abs(x-y) for x, y in zip(by_line[b], other))
        if delta < 2_000_000:
            print('dual credit', b, line, 'max gap difference ms', delta/1e6)
            excluded.add(b)
print('refit without dual credits', sorted(excluded))
score(False, excluded)
score(True, excluded)
