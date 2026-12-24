"""Second reader's attacks, all chosen AFTER the score. Uses the author's strand.py, so that the planned rule itself is tried.

usage: python3 -I second-attack.py DIR     (needs numpy; about 5 minutes)
"""
import os, sys
from datetime import date
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import strand as s

rows = s.load(sys.argv[1]); rng = np.random.default_rng(2707)
S, B = (s.Table(s.events(rows, s.ALL, g)[0]) for g in ('sperm', 'baleen'))


def shuffled(T, D0=None):
    """strand.shuffle_years with a fixed order: place, day of the year and strandings of each coast in each year stay"""
    D = T.D.copy(); dt = [date.fromordinal(int(o)) for o in T.D]; y = np.array([t.year for t in dt])
    for co in sorted(set(T.co)):
        for dec in sorted(set(y // 10)):
            k = np.flatnonzero((T.co == co) & (y // 10 == dec))
            for a, b in zip(k, rng.permutation(y[k])): D[a] = date(int(b), 1, 1).toordinal() + min(dt[a].timetuple().tm_yday, 365) - 1
    return D


def near(T, D): return int((np.abs(D[T.i] - D[T.j]) <= s.NEAR).sum())


def series(T, D):
    """near pairs joined into series; members minus one, summed"""
    p = list(range(T.n))
    def f(i):
        while p[i] != i: i = p[i]
        return i
    m = np.abs(D[T.i] - D[T.j]) <= s.NEAR
    for i, j in zip(T.i[m], T.j[m]): p[f(i)] = f(j)
    return T.n - len({f(i) for i in range(T.n)})


print('1. one whale in the table twice: "Physty", pushed off at Coney Island on 15 April 1981, ashore again at Oak Beach on 16 April')
k = ~((S.D == date(1981, 4, 16).toordinal()) & (np.abs(S.L[:, 0] - 40.64) < .02)); U = S.sub(k)
r = s.rule(U, U.D, B, B.D, rng, 5000, 5000, True)
print('   counted once: strandings %d near %d chance %.1f p %.3f reference %d R %.2f extra %.3f (%.3f to %.3f), verdict %s' % (U.n, r['near'], r['chance'], r['p'], r['far'], r['Rs'], r['fs'], *r['f_s'], 'YES' if r['yes'] else 'NO' if r['no'] else 'UNDECIDED'))
print('   Mediterranean and US:', [(q[0], q[1], q[2], round(float(q[4]), 2)) for q in r['parts']])

print('2. near pairs and further strandings (series, members minus one) against two chance models, 4000 tables each')
for name, T in (('sperm', S), ('sperm, Physty once', U), ('baleen', B)):
    a, b = near(T, T.D), series(T, T.D)
    for model, f in (('dates moved by 30 days (planned)', lambda: T.D + rng.integers(-30, 31, T.n)), ('years shuffled in coast and decade', lambda: shuffled(T))):
        z = np.array([(lambda D: (near(T, D), series(T, D)))(f()) for _ in range(4000)])
        print('   %-19s %-35s near %d, chance %.1f, p %.4f | further strandings %d, chance %.1f, p %.4f, surplus %.3f' % (name, model, a, z[:, 0].mean(), (1 + (z[:, 0] >= a).sum()) / 4001, b, z[:, 1].mean(), (1 + (z[:, 1] >= b).sum()) / 4001, (b - z[:, 1].mean()) / T.n))

print('3. the whole planned rule at other limits')
keep = s.DMIN, s.DMAX, s.NEAR, s.FAR
for lo, hi, n, f in ((50, 300, 10, 60), (50, 200, 10, 60), (50, 400, 10, 60), (50, 500, 10, 60), (50, 1000, 10, 60), (50, 300, 14, 60), (50, 300, 10, 90), (50, 300, 10, 120)):
    s.DMIN, s.DMAX, s.NEAR, s.FAR = lo, hi, n, f; X, Y = (s.Table(s.events(rows, s.ALL, g)[0]) for g in ('sperm', 'baleen')); r = s.rule(X, X.D, Y, Y.D, rng, 5000, 5000, True)
    print('   %d-%d km, near 0-%d, reference to %d: near %d chance %.1f p %.4f, extra %.3f (%.3f to %.3f), minus baleen %.3f to %.3f, verdict %s' % (lo, hi, n, f, r['near'], r['chance'], r['p'], r['fs'], *r['f_s'], *r['f_d'], 'YES' if r['yes'] else 'NO' if r['no'] else 'UNDECIDED'))
s.DMIN, s.DMAX, s.NEAR, s.FAR = keep

print('4. planted long series (one stranding draws others 50-300 km away to the 10 days after it), 400 tables a row')
real = s.extra(S, S.D)
for ks, m in ((0, 0), (12, 2), (1, 7), (2, 7), (3, 5), (4, 4), (3, 7)):
    out = []
    for _ in range(400):
        D, E = shuffled(S), shuffled(B); used = np.zeros(S.n, bool); made = 0
        for _ in range(ks):
            for a in rng.permutation(S.n):
                x = s.km(S.L[a][None], S.L); c = np.flatnonzero(~used & (x >= 50) & (x <= 300))
                if not used[a] and len(c) >= m - 1:
                    c = rng.choice(c, m - 1, replace=False); D[c] = D[a] + rng.integers(1, 11, m - 1); used[c] = used[a] = True; made += m - 1; break
        r = s.rule(S, D, B, E, rng, 200, 400); out.append((made, r['yes'], r['no'], not (r['yes'] or r['no']), r['fs'], r['fs'] <= real))
    o = np.array(out, float); print('   %2d series of %d: further strandings made %.0f (%.3f each) | yes %.2f no %.2f undecided %.2f | median extra %.3f | as low as real %.3f' % (ks, m, o[:, 0].mean(), o[:, 0].mean() / S.n, *o[:, 1:4].mean(0), np.median(o[:, 4]), o[:, 5].mean()), flush=True)
