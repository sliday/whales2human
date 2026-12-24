#!/usr/bin/env python3
"""Corrections made AFTER the score and the review.  python3 -I matched.py DIR   (about two minutes)

M1 the authors' link with like paired with like: slope before a departure against the time of that departure.
M2 how often the planned test finds planted calling when it is matched to that link and not to the mixed pair.
M3 the same with twice as many mornings, judged by the whole verdict rule of the plan.
"""
import copy, csv, os, random, sys
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'score.py')).read()
exec(src[:src.rindex('main()')])          # the frozen functions, without running the program

M = load(sys.argv[1]); rng = random.Random(3)
for r in csv.DictReader(open(os.path.join(sys.argv[1], 'deptime2first.txt')), delimiter='\t'):
    k = r['date'][:6] + r['date'][-2:]
    M[k.replace('/', '.')]['pubfirst'] = float(r['slope.first'])


def hour(mn, end):
    """Slope over the recorded minutes of the hour before `end`, dB an hour (no limit on missing minutes)."""
    p = [(t, mn[t]) for t in range(int(end) - 60, int(end)) if t in mn]
    mt = sum(a for a, _ in p) / len(p)
    return 60 * sum((a - mt) * b for a, b in p) / sum((a - mt) ** 2 for a, _ in p)


def three(X, slope_first, slope_large):
    f, d = (lambda m: m['fd']), (lambda m: m['d'])
    return [partial(X, f, slope_first)[0], partial(X, d, slope_large)[0], partial(X, f, slope_large)[0]]


print('correlation less roost, cloud and rain: first with first, largest with largest, first with slope before largest (plan)')
print('M1 authors\' slopes   %.2f %.2f %.2f' % tuple(three(M, lambda m: m['pubfirst'], lambda m: m['pub'])))
print('   my hour slopes   %.2f %.2f %.2f' % tuple(three(M, lambda m: hour(m['min'], m['fd']), lambda m: hour(m['min'], m['d']))))


def many(X, size, n):
    S, _ = risk_sets(X); R = []
    for _ in range(n):
        fake(X, 'calls', size, rng, 7, 2, 0); E = events(X, S, field='fake'); p = chance(E, rng, 400)
        R.append(three(X, lambda m: hour(m['fake'], m['fd']), lambda m: hour(m['fake'], m['d'])) +
                 [effect(E)[0], verdict_of(X, S, E, p, .9), verdict_of(X, S, E, p, 1.15), p <= .05])
    md = [sorted(r[c] for r in R)[n // 2] for c in range(4)]
    sh = lambda c, v: 100 * sum(r[c] == v for r in R) / n
    return tuple(md) + tuple(sh(c, v) for c in (4, 5) for v in ('YES', 'NO', 'UNDECIDED')) + (sh(6, True),)


F = '%4.1f | %.2f %.2f %.2f | %.2f | %3.0f %3.0f %3.0f | %3.0f %3.0f %3.0f | %3.0f'
print('M2 planted calling, 400 sets a row: size | the three correlations | same-clock effect | yes no undecided, limit 0.9 | the same, limit 1.15 | p at or under .05')
for size in (3.3, 4, 4.5):
    print('   ' + F % ((size,) + many(M, size, 400)), flush=True)
print('M3 twice as many mornings (each morning used twice with new sound), 200 sets a row')
for name, tag in (('60 mornings, 12 roosts', True), ('60 mornings, the same 6 roosts', False)):
    X = {}
    for q in '01':
        for k, m in M.items():
            m = copy.deepcopy(m); m['roost'] += q if tag else ''; X[k + '_' + q] = m
    for size in (3.3, 4):
        print('   %-31s' % name + F % ((size,) + many(X, size, 200)), flush=True)
