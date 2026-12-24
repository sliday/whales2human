#!/usr/bin/env python3
"""Checks chosen AFTER the planned score.  python3 -I posthoc.py DIR"""
import math, os, random, sys
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'score.py')).read()
exec(src[:src.rindex('main()')])          # the frozen functions, without running the program

M = load(sys.argv[1]); S, _ = risk_sets(M); E = events(M, S); O = events(M, S, own=True); rng = random.Random(1)


def per_minute(M, x):
    """Change of the hour slope (dB/h) for a departure ten minutes later, less roost, cloud and rain."""
    _, a = partial(M, lambda m: m['fd'], lambda m: m['cloud'] ** 2)
    _, b = partial(M, x, lambda m: m['cloud'] ** 2)
    return 10 * sum(u * v for u, v in zip(a, b)) / sum(u * u for u in a)


print('H1 size of the window effect: change of the hour slope for leaving 10 minutes later, dB/h')
q = window_only(M); real = lambda m: rise(m['min'], m['d'], 60)
print('   measured %.1f, window alone %.1f, left over %.1f' % (per_minute(M, real), per_minute(M, lambda m: q[id(m)]), per_minute(M, lambda m: real(m) - q[id(m)])))

J = []
for k in M:
    X = {i: m for i, m in M.items() if i != k}; z = window_only(X); a = per_minute(X, real); b = per_minute(X, lambda m: z[id(m)]); J.append((a, b, a - b, b / a))
n = len(J); se = [math.sqrt((n - 1) / n * sum((x[c] - sum(y[c] for y in J) / n) ** 2 for x in J)) for c in range(4)]
print('   jackknife standard errors: measured %.1f, window alone %.1f, left over %.1f; share made by the window %.0f%% +- %.0f' % (se[0], se[1], se[2], 100 * per_minute(M, lambda m: q[id(m)]) / per_minute(M, real), 100 * se[3]))
print('H2 the planned effect without each single morning')
r = []
for k in M:
    X = {i: m for i, m in M.items() if i != k}; s, _ = risk_sets(X); e = events(X, s); r.append((effect(e)[0], k, chance(e, rng, 4000)))
r.sort(); print('   lowest', ['%s %.2f p %.3f' % (k, b, p) for b, k, p in r[:3]], 'highest', ['%s %.2f p %.3f' % (k, b, p) for b, k, p in r[-3:]])
print('   p at or under .05 without', sum(p <= .05 for _, _, p in r), 'of', len(r), 'mornings')

print('H3 own window less same clock, effect: measured %.2f. In 400 invented sets each:' % (effect(O)[0] - effect(E)[0]))
d0 = effect(O)[0] - effect(E)[0]
for world, size in (('none', 0), ('early', 0), ('calls', 2), ('calls', 3.3)):
    D = []; w = []
    for _ in range(400):
        fake(M, world, size, rng, 7, 2, 0)
        D.append(effect(events(M, S, field='fake', own=True))[0] - effect(events(M, S, field='fake'))[0])
        z = window_only(M, 'fake'); w.append(per_minute(M, lambda m: z[id(m)]))
    D.sort(); w.sort()
    print('   %-5s %.1f: middle %.2f, as large as measured in %.0f%%; window alone %.1f dB/h (95%% %.1f to %.1f)' % (
        world, size, D[200], 100 * sum(x >= d0 for x in D) / 400, w[200], w[10], w[389]))
print('H4 cloud and rain alone, log odds of leaving next (per 30% cloud, rain):', ['%.2f' % b for b in cox([x for _, x in E], 2)[0]])
