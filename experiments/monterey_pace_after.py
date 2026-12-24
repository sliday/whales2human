"""POST HOC for T-1651, written after the score, decides nothing. FILE.npz [heldout]: how evenly is the decay spread, by year, and with visits close in time tied together."""
import sys, datetime as dt, numpy as np
import monterey_pace_second as S
from math import comb
z = np.load(sys.argv[1]); held = len(sys.argv) > 2
H = S.hours(z['T'], z['O'], held); first = dict(zip(H['v'].tolist(), H['first'].tolist()))
T = z['T'][z['T']['keep']]; allv = S.hours(z['T'], z['O'], False)
print('trains kept in all visits', len(T), 'in the visits used', int(np.isin(T['hour'], H['h']).sum()), 'visits before the drop', len(np.unique(allv['v'])), 'after', len(np.unique(H['v'])))
g = {n: S.pairs(H, a, b)[1] for n, a, b in (('near', 2, 6), ('day', 18, 30), ('two', 42, 54))}
sg = lambda k, n: sum(comb(n, i) for i in range(k, n + 1)) / 2 ** n
d = {v: g['near'][v] - g['day'][v] for v in g['near'] if v in g['day']}
x = np.array(list(d.values())); s = np.sort(x)[::-1]
print('decay', len(x), 'mean %.4f median %.4f' % (x.mean(), np.median(x)), 'larger in', (x > 0).sum(), 'sign test one-sided %.4f' % sg((x > 0).sum(), len(x)))
for k in (1, 3, 5, 10): print('  without the', k, 'largest: mean %.4f p %.5f' % (s[k:].mean(), S.pval(s[k:])))
v = list(d); print('  same visits: near %.4f day %.4f' % (np.mean([g['near'][i] for i in v]), np.mean([g['day'][i] for i in v])))
def tied(q, days):
    ks = sorted(q, key=lambda i: first[i]); b = {}; c = -1; last = None
    for i in ks:
        if last is None or first[i] - last > days: c += 1; start = first[i]
        last = first[i]; b.setdefault(c, []).append(q[i])
    return np.array([np.sum(u) for u in b.values()])
def month(q):
    b = {}
    for i in q: a = dt.date.fromordinal(first[i]); b[a.year, a.month] = b.get((a.year, a.month), 0) + q[i]
    return np.array(list(b.values()))
_, gn, _ = S.pairs(H, 2, 6, noise=True)
for n, q in (('near', g['near']), ('noise', gn), ('decay', d), ('day later', g['day']), ('two days', g['two'])):
    m = month(q); print(n, 'calendar months as the unit:', len(m), 'months, p %.5f, sum above 0 in %d' % (S.pval(m), (m > 0).sum()))
for y in sorted({dt.date.fromordinal(first[i]).year for i in g['near']}):
    a = [g['near'][i] for i in g['near'] if dt.date.fromordinal(first[i]).year == y]; b = [d[i] for i in d if dt.date.fromordinal(first[i]).year == y]
    print(y, 'near', len(a), 'closer', sum(i > 0 for i in a), 'gain %.3f' % np.mean(a), 'decay visits', len(b), 'mean %.3f' % (np.mean(b) if b else np.nan))
