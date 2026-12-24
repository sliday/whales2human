#!/usr/bin/env python3
"""Second count of the planned effect, written from plan.md, sharing no code with score.py. Standard library only.
python3 -I recount.py DIR"""
import csv, math, random, sys
from collections import defaultdict
from statistics import fmean, linear_regression

d = sys.argv[1] + '/'
rows = lambda f: list(csv.DictReader(open(d + f), delimiter='\t'))
info = {}
for a, b in zip(rows('deptime2.txt'), rows('deptime2first.txt')):
    assert a['date'] == b['date'] and a['roost'] == b['roost']
    dd, mm, yy = a['date'].split('/')
    info[dd + mm + yy[2:]] = (a['roost'], int(b['fdtime']), float(a['cloud']) / 30, float(a['rain'] == 'Yes'))
sound = defaultdict(lambda: defaultdict(list))
for r in rows('allpsde.txt'):
    if r['psd'] not in ('NA', 'NaN', ''):
        sound[r['date'].split('_')[0].replace('.', '')][math.floor(float(r['time.sun']) + 1e-6)].append(float(r['psd']))


def slope(k, end):
    p = [(u, fmean(sound[k][u])) for u in range(end - 30, end) if u in sound[k] and len(sound[k][u]) >= 30]
    return 6 * linear_regression(*zip(*p)).slope if len(p) >= 24 else None


sets = []
for k, (ro, fd, c, w) in info.items():
    me = slope(k, fd - 5)
    late = [(slope(j, fd - 5),) + v[2:] for j, v in info.items() if v[0] == ro and v[1] > fd]
    late = [x for x in late if x[0] is not None]
    if me is not None and late:
        sets.append([(me, c, w)] + late)


def loss(b):
    t = .025 * sum(v * v for v in b)
    for s in sets:
        z = [sum(p * q for p, q in zip(x, b)) for x in s]; m = max(z)
        t += m + math.log(sum(math.exp(v - m) for v in z)) - z[0]
    return t


def search(b, free):
    """Plain pattern search: try steps along each free number and shrink the step."""
    step = 1.0; best = loss(b)
    while step > 1e-7:
        moved = False
        for a in free:
            for s in (step, -step):
                t = b[:]; t[a] += s; v = loss(t)
                if v < best - 1e-13:
                    b, best, moved = t, v, True
        if not moved:
            step /= 2
    return b, best


b, best = search([0.0] * 3, (0, 1, 2)); g, _ = search([0.0] * 3, (1, 2))
# standard error from the profile: how the best loss grows when the effect is moved by a little
h = .05; curve = (search([b[0] + h] + b[1:], (1, 2))[1] + search([b[0] - h] + b[1:], (1, 2))[1] - 2 * best) / h ** 2
se = curve ** -.5
rng = random.Random(5); n = 40000; tot = [0.0] * n
for s in sets:
    z = [math.exp(x[1] * g[1] + x[2] * g[2]) for x in s]
    for i, v in enumerate(rng.choices([x[0] for x in s], weights=z, k=n)):
        tot[i] += v
obs = sum(s[0][0] for s in sets)
print('departures %d pairs %d effect %.2f (%.2f to %.2f) p=%.4f' % (len(sets), sum(len(s) - 1 for s in sets), b[0], b[0] - 1.96 * se, b[0] + 1.96 * se, sum(t >= obs - 1e-9 for t in tot) / n))
