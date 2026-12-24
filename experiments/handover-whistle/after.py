"""Checks chosen AFTER the score. python3 -I after.py whistles.csv"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handover as h


def show(t, x):
    print('%-58s n %5d effect %+.3f (%+.3f to %+.3f) p %.4f | without %s %.4f' % (
        t, x['n'], x['eff'], x['eff'] - 1.96 * x['se'], x['eff'] + 1.96 * x['se'], x['p'], x['name'], x['p_noname']))


d, days = h.load(sys.argv[1]); y1, y2, y3, own, full, touch = h.outcomes(d)
v = d['var']; rng = np.random.default_rng(2); F = 20000
fol = ~np.isnan(y1); a = np.nan_to_num(y1); full0 = (d['on'] >= h.WINDOW) & (d['off'] + h.WINDOW <= d['dur'])
L = lambda ytr, yte, use: h.link(d, v, ytr, yte, use, rng, F)

print('1. WHAT IS BEHIND MEASURE A?')
show('A as planned', L(a, a, fol))
show('A without whistles touched by another name', L(a, a, fol & ~touch))
show('own name comes again within 5.94 s (all whistles)', L(own, own, full))
show('own name does NOT come again (one minus that)', L(1 - own, 1 - own, full))
show('scores from A, tried on B (another name comes)', L(np.where(fol, a, 0), y2, fol & full))
# mirror of A: among whistles preceded by one within 5.94 s, did that one carry another name?
n = len(a); b1 = np.full(n, np.nan)
for r in np.unique(d['rec']):
    i = np.where(d['rec'] == r)[0]; g = d['on'][i][1:] - d['off'][i][:-1]; k = np.where(g < h.WINDOW)[0]
    b1[i[k + 1]] = (d['cat'][i][k] != d['cat'][i][k + 1]).astype(float)
pre = ~np.isnan(b1); b0 = np.nan_to_num(b1)
show('mirror of A: the whistle BEFORE has another name', L(b0, b0, pre))
both = pre & fol
show('A minus its mirror, whistles with both neighbours', L(a, a - b0, both))

print('\n2. A REPLY MEASURED IN OTHER WAYS')
show('B as planned', L(y2, y2, full))
show('B with touching sounds kept', L(y2, y2, full0))
three = np.isin(d['cat'], [h.NAMES.index(x) for x in ('SW_Yosefa', 'SW_Nikita', 'SW_Nana')])
show('B, only Yosefa, Nikita and Nana', L(y2, y2, full & three))
show('A, only Yosefa, Nikita and Nana', L(a, a, fol & three))
for w in (2.0, 3.0, 10.0, 15.0):
    keep, h.WINDOW = h.WINDOW, w
    z = h.outcomes(d); show('B with a window of %g s' % w, L(z[1], z[1], z[4])); h.WINDOW = keep
if True:
    last = own == 0
    show('B, only whistles after which the own name stops', L(y2, y2, full & last))

print('\n3. BY NAME: effect of the scored forms on A and on B')
for c, nm in enumerate(h.NAMES[:8]):
    u = d['cat'] == c
    x, z = L(a, a, fol & u), L(y2, y2, full & u)
    print('%-10s A %+.3f (se %.3f) p %.3f   B %+.3f (se %.3f) p %.3f' % (nm, x['eff'], x['se'], x['p'], z['eff'], z['se'], z['p']))

print('\n4. SINGLE FORMS (100 or fewer tests, so |z| above 3.3 is worth a look). Difference from the other forms of the')
print('   same name in the same recording, standard error from leaving out days: A, own name again, B, B mirrored')
s = d['rec'] * len(h.NAMES) + d['cat']


def one(f, y, use):
    q = np.unique(s[use], return_inverse=True)[1]; g = h.centre((v[use] == f).astype(float), q, q.max() + 1)
    nu = np.bincount(d['day'][use], g * y[use], len(days)); de = np.bincount(d['day'][use], g * g, len(days))
    if (de > 0).sum() < 8:
        return np.nan, np.nan
    j = ((nu.sum() - nu) / (de.sum() - de))[de > 0]; m = len(j)
    return nu.sum() / de.sum(), np.sqrt((m - 1) / m * ((j - j.mean()) ** 2).sum())


tab = []
for f in np.unique(v):
    if (v == f).sum() < 10:
        continue
    tab.append((f, h.NAMES[d['cat'][v == f][0]], int((v == f).sum()), [one(f, *q) for q in ((a, fol), (own, full), (y2, full), (y3, full))]))
print('forms tried', len(tab))
for f, nm, k, r in sorted(tab, key=lambda x: -max(abs(q[0] / q[1]) if q[1] else 0 for q in x[3][:3]))[:14]:
    print('%3d %-10s %4d  ' % (f, nm, k) + '   '.join('%+.2f (z %+.1f)' % (q[0], q[0] / q[1]) for q in r))

print('\n5. HOW BIG WOULD A HIDDEN HANDOVER HAVE TO BE? planted as in the plan, 300 sets; mean effect our test then reports')
y = (y1, y2, y3, own, full, touch)
for b in (.15, .3, .5, .8):
    q = []
    for _ in range(300):
        w, H = h.plant(d, h.borrowed(d, rng), y2, b, rng)
        x, z = h.link(d, w, a, a, fol, rng, 500), h.link(d, w, y2, y2, full, rng, 500)
        q.append((h.truth(d, w, H, y2, full), z['eff'], z['eff'] <= .002, z['p'] <= .025, h.truth(d, w, H, a, fol), x['eff']))
    q = np.array(q, float).mean(0)
    print('built in B %+.3f -> reported %+.3f, reported as low as ours (+0.002) in %.3f, p<=.025 in %.2f | A built in %+.3f -> reported %+.3f' % tuple(q))

print('\n6. FORMS ABOVE ONE HALF: real, and mean of 1000 sets with borrowed forms')
o = h.nodes(d, v, y1); b = [h.nodes(d, h.borrowed(d, rng), y1) for _ in range(1000)]
for nm in h.NAMES[:7]:
    print('%-10s real %d of %d, borrowed %.1f; widest range real %.2f, borrowed %.2f' % (
        nm, (o[nm][0] > .5).sum(), len(o[nm][0]), np.mean([(x[nm][0] > .5).sum() for x in b]),
        np.ptp(o[nm][0]), np.mean([np.ptp(x[nm][0]) for x in b])))

print('\n7. IS THE INTERVAL HONEST? 1000 sets with borrowed forms, true effect zero. It is not: use the last columns')
for lab, tr, te, use in (('A', a, a, fol), ('B', y2, y2, full), ('M', y2, y2 - y3, full), ('own name again', own, own, full),
                         ('mirror of A', b0, b0, pre), ('A minus mirror', a, a - b0, both), ('B, touching kept', y2, y2, full0)):
    real = L(tr, te, use)['eff']
    q = [h.link(d, h.borrowed(d, rng), tr, te, use, rng, 10) for _ in range(1000)]
    e = np.array([x['eff'] for x in q]); se = np.array([x['se'] for x in q])
    print('%-17s spread of effects %.4f, reported standard error %.4f, interval misses zero in %.3f | real %+.3f, wider interval %+.3f to %+.3f, borrowed as high in %.3f' % (
        lab, e.std(), se.mean(), np.mean(abs(e) > 1.96 * se), real, real - 1.96 * e.std(), real + 1.96 * e.std(), np.mean(e >= real)))
