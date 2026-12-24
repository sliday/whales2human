"""T02. Forecast two shorter return intervals at another role’s onset."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import accumulate
from pathlib import Path
from statistics import mean, median, pstdev
from math import log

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
events = []
for rec, seq in sorted(calls.items()):
    seq.sort(key=lambda i: times[i][0])
    t = {i: times[i][0] for i in seq}
    freq = Counter(t.values())
    used = set()
    for pos, i in enumerate(seq):
        now = t[i]
        history = [j for j in seq[:pos] if now-t[j] <= 30*second]
        if freq[now] > 1 or any(freq[t[j]] > 1 for j in history):
            counts['tie'] += 1
            continue
        past = defaultdict(list)
        for j in reversed(history):
            past[role[j]].append(t[j])
        a = role[i]
        others = [r for r in past if r != a][:2]
        if len(others) < 2 or any(len(past[r]) < 2 for r in [a]+others):
            counts['history'] += 1
            continue
        previous = {r: past[r][0]-past[r][1] for r in [a]+others}
        if any(now-past[r][0] >= previous[r] for r in others):
            counts['already late'] += 1
            continue
        fast = int(now-past[a][0] < previous[a])
        x = []
        for r in others:
            x.extend([log(previous[r]/second), (now-past[r][0])/previous[r]])
        group_gap = median(t[v]-t[u] for u, v in zip(history, history[1:]))
        x.extend([log(previous[a]/second), log(len(history)), log(group_gap/second)])
        targets = [next((j for j in seq[pos+1:] if role[j] == r), None) for r in others]
        if any(j is None or t[j]-now > 10*second for j in targets):
            counts['missing'] += 1
            continue
        if any(freq[t[j]] > 1 for j in targets):
            counts['target tie'] += 1
            continue
        changes = [int(t[j]-past[r][0] < previous[r]) for r, j in zip(others, targets)]
        keep = used.isdisjoint(targets)
        if keep:
            used.update(targets)
        events.append((rec, i, fast, min(changes), x, keep, not bad.intersection(seq)))
        print('case', rec, i, *targets, fast, *changes, keep)

print('excluded', counts, 'recordings', len({e[0] for e in events}))


def evaluate(mode, sample, neighbors):
    complete = True
    groups = defaultdict(list)
    for rec, i, fast, *_ in sample:
        groups[rec, role[i]].append((i, fast))
    shifted = {i: g[k-1][1] for g in groups.values() for k, (i, _) in enumerate(g)}
    print(mode, 'raw', Counter((e[2], e[3]) for e in sample),
          'changed', sum(shifted[e[1]] != e[2] for e in sample))
    days = []
    for tag in tags:
        train = [e for e in sample if e[0][2:6] != tag]
        test = [e for e in sample if e[0][2:6] == tag]
        if not test:
            print(mode, tag, 0)
            continue
        if len(train) < neighbors or len({e[3] for e in train}) < 2:
            print(mode, 'insufficient training', tag, len(train))
            complete = False
            continue
        scales = list(map(pstdev, zip(*(e[4] for e in train))))
        losses = []
        for rec, i, fast, y, x, *_ in test:
            def distance(e):
                return sum(((u-v)/s)**2 for u, v, s in zip(x, e[4], scales) if s), e[1]
            p = mean(e[3] for e in sorted(train, key=distance)[:neighbors])
            preds = [p]+[min(1, max(0, p+.1 if cue else p-.1)) for cue in (fast, shifted[i])]
            losses.append([(q-y)**2 for q in preds])
            print('prediction', mode, i, y, *preds)
        days.append(list(map(mean, zip(*losses))))
        print(mode, tag, len(test), sum(e[3] for e in test), *days[-1])
    if complete and len(days) >= 2:
        print(mode, 'mean', *map(mean, zip(*days)))
        for j in (0, 2):
            gains = [d[j]-d[1] for d in days]
            print(mode, 'gain', j, mean(gains), 'omit',
                  [mean(gains[:i]+gains[i+1:]) for i in range(len(days))])


for k in (15, 7):
    evaluate(f'all{k}', events, k)
    evaluate(f'clean{k}', [e for e in events if e[6]], k)
    evaluate(f'disjoint{k}', [e for e in events if e[5]], k)
