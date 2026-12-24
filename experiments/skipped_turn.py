"""T02. Compare projected slots when a marked turn is bypassed."""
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

ms = 10**6
limit = 8000*ms
counts = Counter()
events = []
bypasses = []
for rec, seq in sorted(calls.items()):
    seq.sort(key=lambda i: times[i][0])
    t = [times[i][0] for i in seq]
    r = [role[i] for i in seq]
    freq = Counter(t)
    counts['too early'] += min(4, len(seq))
    for i in range(4, len(seq)):
        a, b, c, d, last = r[i-4:i+1]
        if a != last or len({a, b, c, d}) != 4:
            counts['other history'] += 1
            continue
        period = t[i]-t[i-4]
        if period > limit or any(freq[x] > 1 for x in t[i-4:i+1]):
            counts['long or tied history'] += 1
            continue
        strong = (i >= 5 and r[i-5] == d and t[i]-t[i-5] <= limit
                  and freq[t[i-5]] == 1)
        own = next((t[i-2]-t[j] for j in range(i-5, -1, -1) if r[j] == c), None)
        slots = [(t[j]-t[i-4])/ms for j in (i-3, i-2)]
        if own is not None and own <= limit and t[i-2]+own > t[i]:
            slots.append((t[i-2]+own-t[i])/ms)
        kind = 'missing'
        for j in (i+1, i+2):
            if j >= len(seq) or t[j]-t[i] > limit:
                break
            if freq[t[j]] > 1:
                kind = 'tied'
                break
            if r[j] == c:
                kind = 'bypass' if j == i+1 else 'ordinary'
                break
            if j != i+1 or r[j] != b:
                kind = 'other'
                break
        counts[kind] += 1
        print('window', rec, seq[i-4:i+1], seq[i+1:i+3], kind, strong, slots)
        if kind in ('bypass', 'ordinary'):
            actual = (t[j]-t[i])/ms
            errors = [abs(x-actual) for x in slots]
            print('target', seq[j], actual, errors)
            if kind == 'bypass':
                later = next((k for k in range(j+1, len(seq))
                              if t[k]-t[i] <= limit and r[k] == b), None)
                follow = (seq[later], (t[later]-t[i])/ms) if later is not None else None
                print('deadline', seq[j], slots[0]-actual, follow)
                bypasses.append((seq[j], rec[2:6], errors[0]-errors[1]))
            events.append((kind, rec, strong, not bad.intersection(seq), errors))

print(counts)
for kind in ('bypass', 'ordinary'):
    for check in ('all', 'strong', 'clean', 'own'):
        sample = [(rec, err) for k, rec, strong, clean, err in events if k == kind
                  and {'all': True, 'strong': strong, 'clean': clean, 'own': len(err) == 3}[check]]
        gains = []
        for tag in tags:
            rows = [err for rec, err in sample if rec[2:6] == tag]
            if rows:
                means = list(map(mean, zip(*rows)))[:3 if check == 'own' else 2]
                gains.append(means[0]-means[1])
                print(kind, check, tag, len(rows), means)
        print(kind, check, 'n', len(sample), 'gain', mean(gains) if gains else None)
        if len(gains) > 1:
            print('omit', [mean(gains[:i]+gains[i+1:]) for i in range(len(gains))])

for omit, _, _ in bypasses:
    by_day = defaultdict(list)
    for line, tag, gain in bypasses:
        if line != omit:
            by_day[tag].append(gain)
    if by_day:
        print('drop case', omit, mean(map(mean, by_day.values())))
