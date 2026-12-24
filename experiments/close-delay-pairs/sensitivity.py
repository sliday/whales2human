"""Post hoc checks for #2583. Python 3.10+, standard library only."""
import csv
import hashlib
import statistics as st
import sys
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import prod, sqrt
from pathlib import Path

path = Path(sys.argv[1])
if hashlib.sha256(path.read_bytes()).hexdigest() != '5096d1f1d64751c4dd18790931bc7a51c66b7ebc4cf42e0e3725a560ed0e6831':
    raise ValueError('Expected the #2189 window table at 60fd31a1')
with path.open() as stream:
    rows = [r for r in csv.DictReader(stream) if int(r['shift']) == 0]
days = sorted({r['day'] for r in rows})


def sign(x):
    return (x > 0) - (x < 0)


def pairs(day, cap):
    groups = [[r for r in rows if r['day'] == day and int(r['group']) == g] for g in (0, 1)]
    early = [[r for r in group if int(r['early'])] for group in groups]
    late = [[r for r in group if not int(r['early'])] for group in groups]
    ref = []
    for field in ('lag34', 'log_rms3'):
        a, b = [st.median(float(r[field]) for r in group) for group in early]
        ref.append(sign(b-a))
    edges = []
    for x, y in product(*late):
        i, j = sorted((int(x['sample']), int(y['sample'])))
        if 0 < j-i <= cap:
            edges.append((j-i, i, j, x, y))
    used, out = set(), []
    for _, i, j, x, y in sorted(edges, key=lambda e: e[:3]):
        if {i, j} & used:
            continue
        used.update((i, j))
        a, b = int(x['lag34']), int(y['lag34'])
        level = ref[1] * sign(float(y['log_rms3']) - float(x['log_rms3']))
        out.append((a, b, ref[0], level))
    return out


def values(ps, half=True):
    lag = [s * sign(b-a) for a, b, s, _ in ps]
    level = [v for *_, v in ps]

    def mean(scores):
        return F(2*scores.count(1) + (scores.count(0) if half else 0), 2*len(scores))

    return mean(lag), mean(level)


def panel(scores, drop='none'):
    keep = [v for d, v in scores.items() if not d.startswith(drop)]
    return tuple(map(st.mean, zip(*keep)))


def passes(scores):
    # Three dates in the primary panel. No separate date floor for omissions.
    if len(scores) < 3:
        return False
    for drop in ['none', *scores, '202007']:
        p = panel(scores, drop)
        if not p or p[0] <= max(p[1], F(1, 2)):
            return False
    return True


def display(scores, drop='none'):
    return '/'.join(f'{float(x):.6f}' for x in panel(scores, drop))


def error_counts(ps):
    # Each peak appears once. Convolve the exact counts of doubled credits.
    counts = Counter({0: 1})
    for a, b, s, _ in ps:
        new = Counter()
        for x, y in product((-1, 0, 1), repeat=2):
            credit = 1 + s*sign(b+y-a-x)
            for total, n in counts.items():
                new[total+credit] += n
        counts = new
    return {F(total, 2*len(ps)): n for total, n in counts.items()}


print('cap pairs by date, all, omit July 4, omit July, pass (delay/level)')
print(*days)
for cap in (2000, 3000, 4000, 5000, 8000):
    by_day = {d: pairs(d, cap) for d in days}
    scores = {d: values(ps) for d, ps in by_day.items() if ps}
    print(cap, [len(ps) for ps in by_day.values()], display(scores),
          display(scores, '20200704'), display(scores, '202007'), passes(scores))
    if cap == 4000:
        matched = {d: ps for d, ps in by_day.items() if ps}

print('nominal counts (correct, tied, wrong), delay and level')
for d, ps in matched.items():
    lag = [s*sign(b-a) for a, b, s, _ in ps]
    level = [v for *_, v in ps]
    print(d, *[tuple(v.count(i) for i in (1, 0, -1)) for v in (lag, level)],
          'paired group lags', sorted(a for a, *_ in ps), sorted(b for _, b, *_ in ps))
    print('  lag differences', sorted(b-a for a, b, *_ in ps),
          'delay beats level', sum(x > y for x, y in zip(lag, level)))
print('20 June early group 0', sorted(int(r['lag34']) for r in rows
      if r['day'] == '20200620' and int(r['early']) and r['group'] == '0'))
nominal = {d: values(ps) for d, ps in matched.items()}
zero = {d: values(ps, half=False) for d, ps in matched.items()}
print('zero credit for ties', display(zero), display(zero, '20200704'),
      display(zero, '202007'), passes(zero))
diff = [x-y for x, y in nominal.values()]
flips = [sum(x*s for x, s in zip(diff, ss)) for ss in product((-1, 1), repeat=len(diff))]
print('date contrasts', *map(float, diff), 'one-sided p', sum(x >= sum(diff) for x in flips)/len(flips))
assert len(diff) == 4
width = 3.182446305 * st.stdev(diff) / sqrt(len(diff))  # t(3), 97.5th percentile
print('mean and approximate 95% t limits', *[round(float(st.mean(diff))+i*width, 6) for i in (0, -1, 1)])

mass = above = gate = 0
for draw in product(*(error_counts(ps).items() for ps in matched.values())):
    scores = {d: (x, nominal[d][1]) for d, (x, n) in zip(matched, draw)}
    weight = prod(n for x, n in draw)
    mass += weight
    x, y = panel(scores)
    above += weight*(x > y)
    gate += weight*passes(scores)
assert mass == 9**sum(map(len, matched.values()))
print('uniform independent lag errors, Pr(delay > level), Pr(full rule)',
      round(above/mass, 8), round(gate/mass, 8))
