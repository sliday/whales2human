#!/usr/bin/env python3
"""Reviewer's recount of T-2682, written from plan.md. Shares no code with score.py or recount.py. Standard library only.
python3 -I check.py DIR     (DIR as in plan.md; also reads playbacks.txt)"""
import csv, math, os, sys

D = sys.argv[1]


def read(name):
    with open(os.path.join(D, name), newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def ols(X, y):
    """Least squares by Gram-Schmidt. Returns coefficients' last entry, its standard error, residual df."""
    Q = []
    for col in zip(*X):
        v = list(col); start = sum(a * a for a in v)
        for q in Q:
            c = sum(a * b for a, b in zip(v, q)); v = [a - c * b for a, b in zip(v, q)]
        n = math.sqrt(sum(a * a for a in v))
        if n * n > 1e-10 * start:
            Q.append([a / n for a in v]); last = n
    r = list(y)
    for q in Q:
        c = sum(a * b for a, b in zip(r, q)); r = [a - c * b for a, b in zip(r, q)]
    df = len(y) - len(Q); s2 = sum(a * a for a in r) / df
    return c / last, math.sqrt(s2) / last, df


# ---- mornings
mornings = []
big = {r['date']: r for r in read('deptime2.txt')}
for r in read('deptime2first.txt'):
    b = big[r['date']]
    assert (b['roost'], b['cloud'], b['rain']) == (r['roost'], r['cloud'], r['rain'])
    d, m, y = r['date'].split('/')
    mornings.append(dict(key='%s.%s.%s' % (d, m, y[-2:]), roost=r['roost'], first=int(r['fdtime']), large=int(b['dtime']),
                         cloud=float(r['cloud']), rain=int(r['rain'] == 'Yes'), sfirst=float(r['slope.first']),
                         slarge=float(b['slope']), total={}, count={}, last=-999.0))
by = {m['key']: m for m in mornings}
for r in read('allpsde.txt'):
    m = by[r['date'].split('_')[0]]; t = float(r['time.sun']); m['last'] = max(m['last'], t)
    try:
        v = float(r['psd'])
    except ValueError:
        continue
    if v != v:
        continue
    k = math.floor(t + 1e-6)
    m['total'][k] = m['total'].get(k, 0) + v; m['count'][k] = m['count'].get(k, 0) + 1
print('A. mornings %d, roosts %d; recordings whose last second is within a minute of the largest departure: %d' % (
    len(mornings), len({m['roost'] for m in mornings}), sum(abs(m['last'] - m['large']) <= 1 for m in mornings)))


def slope(m, end, width=30):
    t = [k for k in range(end - width, end) if m['count'].get(k, 0) >= 30]
    if len(t) < .8 * width:
        return None
    v = [m['total'][k] / m['count'][k] for k in t]; c = sum(t) / len(t)
    return 6 * sum((a - c) * b for a, b in zip(t, v)) / sum((a - c) ** 2 for a in t)      # tens of dB an hour


def build(own=False, width=30, lead=5):
    sets = []; lost = 0
    for a in mornings:
        e = a['first'] - lead; s = slope(a, e, width)
        if s is None:
            continue
        rows = [(s, a['cloud'] / 30, a['rain'])]
        for b in mornings:
            if b['roost'] == a['roost'] and b['first'] > a['first']:
                z = slope(b, e, width)
                if z is None:
                    lost += 1; continue
                rows.append((slope(b, b['first'] - lead, width) if own else z, b['cloud'] / 30, b['rain']))
        if len(rows) > 1:
            sets.append((a, rows))
    return sets, lost


def nll(sets, b, ridge):
    t = ridge / 2 * sum(v * v for v in b)
    for _, rows in sets:
        z = [sum(p * q for p, q in zip(b, r)) for r in rows]; h = max(z)
        t += h - z[0] + math.log(sum(math.exp(v - h) for v in z))
    return t


def golden(f, lo, hi):
    g = (math.sqrt(5) - 1) / 2
    while hi - lo > 1e-6:
        x, y = hi - g * (hi - lo), lo + g * (hi - lo)
        if f(x) < f(y):
            hi = y
        else:
            lo = x
    return (lo + hi) / 2


def minimise(sets, fixed=None, ridge=.05, use=(1, 2)):
    """Cyclic one-dimensional searches; fixed holds the calling effect at a value."""
    b = [fixed or 0.0, 0.0, 0.0]; old = 9e9
    for _ in range(400):
        for j in ((0,) if fixed is None else ()) + tuple(use):
            b[j] = golden(lambda v: nll(sets, b[:j] + [v] + b[j + 1:], ridge), b[j] - 4, b[j] + 4)
        now = nll(sets, b, ridge)
        if old - now < 1e-11:
            break
        old = now
    return b, now


def fit(sets, ridge=.05, use=(1, 2)):
    b, best = minimise(sets, None, ridge, use); h = .1
    c = (minimise(sets, b[0] + h, ridge, use)[1] + minimise(sets, b[0] - h, ridge, use)[1] - 2 * best) / h ** 2
    return b[0], 1 / math.sqrt(c), minimise(sets, 0.0, ridge, use)[1] - best


def chance(sets, weather=True, n=20000):
    """Exact distribution of the summed rise, departure by departure, on a fine grid (no random draws)."""
    b = minimise(sets, 0.0)[0] if weather else [0, 0, 0]
    grid = 1e-3; dist = {0: 1.0}
    for _, rows in sets:
        w = [math.exp(b[1] * r[1] + b[2] * r[2]) for r in rows]; s = sum(w); new = {}
        for r, p in zip(rows, w):
            k = round(r[0] / grid)
            for u, q in dist.items():
                new[u + k] = new.get(u + k, 0) + q * p / s
        dist = new
    obs = sum(round(rows[0][0] / grid) for _, rows in sets)
    return sum(q for u, q in dist.items() if u >= obs)


def show(name, sets, weather=True, ridge=.05):
    b, se, gain = fit(sets, ridge, (1, 2) if weather else ())
    print('   %-38s %.2f (%.2f to %.2f), p %.4f, likelihood-ratio one-sided p %.3f' % (
        name, b, b - 1.96 * se, b + 1.96 * se, chance(sets, weather), .5 * math.erfc(math.copysign(math.sqrt(max(gain, 0)), b))))


S, lost = build()
print('B. departures %d, pairs %d, pairs dropped %d' % (len(S), sum(len(r) - 1 for _, r in S), lost))
show('same clock (planned)', S)
show('own window', build(own=True)[0])
show('same clock, no weather', S, False)
show('same clock, ridge 0.0005', S, True, .0005)
for r in sorted({a['roost'] for a, _ in S}):
    print('   without %-11s %.2f' % (r, fit([s for s in S if s[0]['roost'] != r])[0]))
n = [rows[0][0] > x[0] for _, rows in S for x in rows[1:]]
print('   leaver rose more in %d of %d pairs' % (sum(n), len(n)))

print('   leavers whose calling FELL over the window: %d of %d; all mornings read there: %d of %d' % (
    sum(r[0][0] < 0 for _, r in S), len(S), sum(x[0] < 0 for _, r in S for x in r), sum(len(r) for _, r in S)))

print('C. the published link, roost as fixed terms, cloud and rain allowed for')
R = sorted({m['roost'] for m in mornings})
for label, s, t in (('slope before LARGEST, largest departure', 'slarge', 'large'), ('slope before LARGEST, first departure (page)', 'slarge', 'first'),
                    ('slope before FIRST, first departure', 'sfirst', 'first')):
    b, se, df = ols([[float(m['roost'] == r) for r in R] + [m['cloud'], m['rain'], m[s]] for m in mornings], [m[t] for m in mornings])
    print('   %-46s %.1f min per unit, se %.1f, partial r %.2f' % (label, b, se, (b / se) / math.sqrt((b / se) ** 2 + df)))
print('   mornings where the first departure was not the largest: %d of %d; the two slopes differ on %d' % (
    sum(m['first'] != m['large'] for m in mornings), len(mornings), sum(abs(m['sfirst'] - m['slarge']) > 1e-6 for m in mornings)))

print('D. weather in the chance model')
gap = sorted(b['first'] - a['first'] for a, _ in S for b in mornings if b['roost'] == a['roost'] and b['first'] > a['first'] and slope(b, a['first'] - 5) is not None)
print('   stayers first left a middle %d minutes after the leaver (longest %d); the authors\' rain is for the 30 minutes before each morning\'s OWN departure' % (gap[len(gap) // 2], gap[-1]))
diff = [x[2] != rows[0][2] for _, rows in S for x in rows[1:]]
print('   pairs that differ in rain: %d of %d; same-clock effect with cloud only %.2f, with rain only %.2f' % (
    sum(diff), len(diff), fit(S, .05, (1,))[0], fit(S, .05, (2,))[0]))

print('E. playbacks, first departure, called mornings less wind-noise mornings (min)')
P = [r for r in read('playbacks.txt') if r['treat'] in ('Experimental', 'Control')]
y = [float(r['fdtime']) for r in P]; z = [float(r['treat'] == 'Experimental') for r in P]
for label, X in (('raw', [[1, a] for a in z]), ('less cloud', [[1, float(r['cloud']), a] for r, a in zip(P, z)])):
    b, se, df = ols(X, y); print('   %-10s %.2f, se %.2f, t %.2f, df %d' % (label, b, se, b / se, df))

print('F. size of the window effect (page table, chosen after the score), three ways of naming "the departure"')


def hour(f, end):
    t = [k for k in range(end - 60, end) if k in f]; c = sum(t) / len(t)
    return 60 * sum((k - c) * f[k] for k in t) / sum((k - c) ** 2 for k in t), len(t)


for m in mornings:
    m['curve'] = {k: m['total'][k] / m['count'][k] for k in m['total'] if m['count'][k] >= 30}


def table(ms, end, out):
    real, alone, base = [], [], []
    for m in ms:
        f = {}; y = 0
        for k in range(m[end] - 60, m[end]):
            z = [o['curve'][k] - o['curve'][k - 1] for o in ms if o is not m and k in o['curve'] and k - 1 in o['curve']]
            y += sum(z) / len(z) if z else 0; f[k] = y
        real.append(hour(m['curve'], m[end])[0]); alone.append(hour(f, m[end])[0])
        base.append([float(m['roost'] == r) for r in R] + [m['cloud'], m['rain'], m[out]])
    a, b = 10 * ols(base, real)[0], 10 * ols(base, alone)[0]
    return a, b, b / a


for label, end, out in (('hour to LARGEST against first (page)', 'large', 'first'), ('hour to LARGEST against largest', 'large', 'large'), ('hour to FIRST against first', 'first', 'first')):
    a, b, q = table(mornings, end, out); J = [table([x for x in mornings if x is not m], end, out) for m in mornings]; n = len(J)
    se = [math.sqrt((n - 1) / n * sum((x[c] - sum(y[c] for y in J) / n) ** 2 for x in J)) for c in range(3)]
    print('   %-38s measured %.1f (se %.1f), window alone %.1f (se %.1f), share %.0f%% +- %.0f' % (label, a, se[0], b, se[1], 100 * q, 100 * se[2]))
