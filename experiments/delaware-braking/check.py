"""Recount using endpoint buckets, exact decimal depths and no score imports.
Run after the digest check in score.py on the same file.
"""
from collections import defaultdict
from decimal import Decimal
from itertools import groupby
from statistics import mean
import sys

tables = {k: [] for k in ('197a', '197b', '206a', '206c')}
with open(sys.argv[1]) as f:
    for line in f:
        if '"sw03_' not in line:
            continue
        _, t, tag, z = line.split()
        k = tag[6:-1]
        if k in tables:
            tables[k].append((round(Decimal(t)*1000000), Decimal(z)))

U = 1000000


def buckets(k, offset):
    bins = defaultdict(list)
    readings = {}
    for t, group in groupby(sorted(tables[k], key=lambda p: p[0]), key=lambda p: p[0]):
        z = next(group)[1]
        tick = -((offset*U-t)//(10*U))
        bins[tick].append(t)
        if (10*tick+offset)*U-t <= 2*U:
            readings[tick] = z
    spread = {}
    for tick, times in bins.items():
        if len(times) >= 4:
            gaps = sorted(r-l for l, r in zip(times, times[1:]))
            spread[tick] = gaps[-1]-gaps[0]
    return readings, spread


for a, b, d in [('197a', '197b', 4644), ('206a', '206c', 4423)]:
    losses = []
    missing = []
    for sender, receiver, shift in [(a,b,d), (b,a,-d)]:
        A, x = buckets(sender, shift)
        B, y = buckets(receiver, 0)
        # Descriptive only. Separate runs at mark gaps above five minutes.
        times = sorted(t for t, _ in tables[receiver])
        cuts = [r for l,r in zip(times,times[1:]) if r-l > 300*U]
        runs = [0]*(1+len(cuts))
        both = A.keys() & B.keys()
        for i in sorted(both):
            if i < 3 or min(A[i], B[i]) < 100:
                continue
            if not set(range(i-3, i+1)) <= both or not {i-1,i} <= x.keys() & y.keys():
                continue
            h = (abs(B[i-2]-B[i-1])+3*abs(B[i-1]-B[i]))/4
            shared = (9*h+abs(A[i]-A[i-1]))/10
            cue = x[i] > x[i-1]
            updated = shared*4/5 if cue else shared
            if i+1 not in B:
                missing.append(shared-updated)
                continue
            runs[sum(t <= i*10*U for t in cuts)] += 1
            actual = abs(B[i+1]-B[i])
            losses.append((cue, abs(actual-h), abs(actual-shared), abs(actual-updated)))
        print(receiver, "scored by run", runs)
    flags, own, baseline, update = zip(*losses)
    print(a, len(flags), sum(flags), 'H S updated',
          *(round(mean(col), 6) for col in (own, baseline, update)))
    print('missing', len(missing), 'total possible rescue', round(sum(missing), 6),
          'min excess MAE', round((sum(update)-sum(baseline)-sum(missing)) /
                                  (len(flags)+len(missing)), 6))
