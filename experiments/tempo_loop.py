"""T02. Test closed acceleration sequences in recorded role order."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import accumulate
from pathlib import Path
from statistics import mean
import random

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
counts = Counter()
tracks = defaultdict(list)
position = {}
intervals = {}
events = []
for rec, seq in sorted(calls.items()):
    seq.sort(key=lambda i: times[i][0])
    t = {i: times[i][0] for i in seq}
    freq = Counter(t.values())
    past = defaultdict(list)
    for i in seq:
        key = rec, role[i]
        rows = past[key]
        if len(rows) >= 2:
            p, q = rows[-2:]
            if t[i]-t[p] <= 30*second and all(freq[t[x]] == 1 for x in (p, q, i)):
                old, new = t[q]-t[p], t[i]-t[q]
                intervals[i] = old, new
                position[i] = key, len(tracks[key])
                tracks[key].append(int(new < old))
        rows.append(i)

    counts['trailing'] += min(3, len(seq))
    free = 0
    for j in range(len(seq)-3):
        a, b, c, end = seq[j:j+4]
        if role[a] != role[end] or len({role[a], role[b], role[c]}) != 3:
            counts['order'] += 1
            continue
        if t[end]-t[a] > 10*second:
            counts['late'] += 1
            continue
        if freq[t[end]] > 1 or any(x not in intervals for x in (a, b, c)):
            counts['history or ties'] += 1
            continue
        old, new = intervals[a]
        if new >= old:
            counts['A not faster'] += 1
            continue
        retained = int(2*(t[end]-t[a]) <= old+new)
        keep = j >= free
        if keep:
            free = j+4
        events.append((rec, a, b, c, end, retained, keep, not bad.intersection(seq)))


def flag(row, offset=0):
    key, index = position[row]
    return tracks[key][(index+offset) % len(tracks[key])]


print('excluded', counts)
print('records', Counter(e[0] for e in events))
common = []
for rec, a, b, c, end, retained, keep, clean in events:
    hit = retained*flag(b)*flag(c)
    prior = None
    if position[b][1] and position[c][1]:
        prior = retained*flag(b, -1)*flag(c, -1)
        common.append((hit, prior))
    print('case', rec, a, b, c, end, flag(b), flag(c), retained, hit, prior, keep, clean)
print('common', len(common), list(map(sum, zip(*common))))
print('flags', Counter((flag(e[2]), flag(e[3]), e[5]) for e in events))

keys = sorted({position[x][0] for e in events for x in e[2:4]})
rng = random.Random(307)
draws = [[rng.randrange(len(tracks[k])) for k in keys] for _ in range(9999)]


def score(mode, sample):
    days = defaultdict(list)
    for rec, a, b, c, end, retained, keep, clean in sample:
        days[rec[2:6]].append((b, c, retained))
    if not days:
        return
    observed, expected = [], []
    totals = [0.0]*len(draws)
    for tag in tags:
        if not days.get(tag):
            continue
        rows = days[tag]
        hits = sum(flag(b)*flag(c)*r for b, c, r in rows)
        simulated = []
        for i, draw in enumerate(draws):
            offsets = dict(zip(keys, draw))
            value = sum(flag(b, offsets[position[b][0]])*flag(c, offsets[position[c][0]])
                        for b, c, r in rows if r)
            simulated.append(value)
            totals[i] += value/len(rows)
        print(mode, tag, len(rows), hits, mean(simulated))
        observed.append(hits/len(rows))
        expected.append(mean(simulated)/len(rows))
    tail = (1+sum(x >= sum(observed) for x in totals))/(1+len(draws))
    print(mode, 'mean', mean(observed), mean(expected), 'tail', tail)
    gains = [x-y for x, y in zip(observed, expected)]
    if len(gains) > 1:
        print(mode, 'omit', [mean(gains[:i]+gains[i+1:]) for i in range(len(gains))])


score('all', events)
score('disjoint', [e for e in events if e[6]])
score('clean', [e for e in events if e[7]])

for rec, a, b, c, end, retained, keep, clean in events:
    if flag(b) and flag(c):
        old, new = intervals[a]
        duration = times[end][0]-times[a][0]
        print('retention', a, old/second, new/second, duration/second, duration <= new)
