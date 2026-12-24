"""Run with pinned S01 dialogue CSV as sole argument."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

path = Path(sys.argv[1])
if hashlib.sha256(path.read_bytes()).hexdigest() != '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2':
    raise ValueError('Wrong S01 version')
with path.open() as f:
    rows = list(csv.DictReader(f))
tags = sorted({r['REC'][:6] for r in rows})
groups = defaultdict(list)
for i, r in enumerate(rows, 2):
    tag = r['REC'][:6]
    if tag == min(t for t in tags if t[:5] == tag[:5]):
        groups[r['REC']].append((float(r['TsTo']), i, r))

counts = Counter()
scores = defaultdict(list)
examples = []
for rec, calls in groups.items():
    calls.sort()
    freq = Counter(c[0] for c in calls)
    pairs = []
    for (s, i, a), (t, j, b) in zip(calls, calls[1:]):
        if "--no-ties" in sys.argv and max(freq[s], freq[t]) > 1:
            counts["tie"] += 1
            continue
        roles = [int(x['Whale']) for x in (a,b)]
        if not 0 < t-s <= 5:
            counts['time'] += 1
        elif min(roles) <= 0 or roles[0] == roles[1]:
            counts['role'] += 1
        elif min(int(x['nClicks']) for x in (a,b)) < 3:
            counts['prefix'] += 1
        elif t-s < float(a['ICI1']) + float(a['ICI2']) + .1:
            counts['early'] += 1
        else:
            delta = 500*(float(a['ICI2'])-float(a['ICI1']))
            if int(b['nClicks']) < 4:
                counts['missing', delta < 0] += 1
                continue
            pairs.append((delta, 1000*float(b['ICI2']), 1000*float(b['ICI3']), i,j))
    for k, (delta, own, target, i,j) in enumerate(pairs):
        errors = [abs(max(0, own+d)-target) for d in (0,delta,pairs[k-1][0])]
        scores[rec[:5]].append(errors)
        examples.append((errors[1]-errors[0],i,j,own,delta,target))
        counts['shiftable'] += len(pairs)>1

print(len(groups), sum(map(len,groups.values())), counts)
def average(values):
    return [round(mean(col), 4) for col in zip(*values)]

dates = {}
for day, values in sorted(scores.items()):
    dates[day] = list(map(mean,zip(*values)))
    print(day,len(values),average(values))
print(average(dates.values()), len(examples), max(examples), min(examples))
print('omit busiest', average(v for d,v in dates.items() if d != max(scores,key=lambda s:len(scores[s]))))
