"""Written after two reviews of T-2707, so after the score. The whole planned rule for every changed limit on the page,
and the two kinds of whale compared when only the years are shuffled.

usage: python3 -I review-rows.py DIR     (needs numpy; about 2 minutes)
"""
import os, sys
from datetime import date
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import strand as s

rows = s.load(sys.argv[1]); rng = np.random.default_rng(27070)
PLAN = dict(DMIN=50., DMAX=300., NEAR=10, FAR=60, MERGE_KM=30., MERGE_D=7)


def tables(**k):
    for a, b in {**PLAN, **k}.items(): setattr(s, a, b)
    return [s.Table(s.events(rows, s.ALL, g)[0]) for g in ('sperm', 'baleen')]


def show(name, S, B):
    r = s.rule(S, S.D, B, B.D, rng, 5000, 5000, True)
    print('%-44s sperm %d, near %d chance %.1f p %.3f, extra %.3f (%.3f to %.3f); minus baleen %.3f to %.3f; %s' % (
        name, S.n, r['near'], r['chance'], r['p'], r['fs'], *r['f_s'], *r['f_d'], 'YES' if r['yes'] else 'NO' if r['no'] else 'UNDECIDED'), flush=True)


def once(S):
    """the whale of 15 and 16 April 1981 counted once"""
    return S.sub(~((S.D == date(1981, 4, 16).toordinal()) & (np.abs(S.L[:, 0] - 40.64) < .02)))


def not_filled(T): return T.sub(np.array([date.fromordinal(int(o)).day not in (1, 15) for o in T.D]))


print('1. the whole planned rule, one limit changed at a time')
for name, k in (('as planned', {}), ('near 0-3 days', dict(NEAR=3)), ('near 0-5 days', dict(NEAR=5)), ('near 0-14 days', dict(NEAR=14)),
                ('50-150 km', dict(DMAX=150.)), ('50-200 km', dict(DMAX=200.)), ('50-400 km', dict(DMAX=400.)), ('50-500 km', dict(DMAX=500.)), ('50-1000 km', dict(DMAX=1000.)),
                ('joined within 10 km and 3 days', dict(MERGE_KM=10., MERGE_D=3)), ('joined within 50 km and 14 days', dict(MERGE_KM=50., MERGE_D=14))):
    show(name, *tables(**k))
S, B = tables()
show('without dates on the 1st and 15th', not_filled(S), not_filled(B))
show('one whale of 1981 counted once', once(S), B)
S4, B4 = tables(DMAX=400.); show('the same, 50-400 km', once(S4), B4)


def shuffled(T):
    D = T.D.copy(); dt = [date.fromordinal(int(o)) for o in T.D]; y = np.array([t.year for t in dt])
    for co in sorted(set(T.co)):
        for dec in sorted(set(y // 10)):
            k = np.flatnonzero((T.co == co) & (y // 10 == dec))
            for a, b in zip(k, rng.permutation(y[k])): D[a] = date(int(b), 1, 1).toordinal() + min(dt[a].timetuple().tm_yday, 365) - 1
    return D


print('2. chance from season, years and place alone: years shuffled within coast and decade, 4000 tables')
S, B = tables(); near = lambda T, D: int((np.abs(D[T.i] - D[T.j]) <= s.NEAR).sum())
zb = np.array([near(B, shuffled(B)) for _ in range(4000)]); b = near(B, B.D)
for name, T in (('all 340', S), ('one whale counted once', once(S))):
    z = np.array([near(T, shuffled(T)) for _ in range(4000)]); a = near(T, T.D)
    d = (a - z.mean()) / T.n - (b - zb.mean()) / B.n; null = (z - z.mean()) / T.n - (zb - zb.mean()) / B.n
    print('   %-23s sperm near %d chance %.1f p %.4f surplus %.3f | baleen near %d chance %.1f p %.4f surplus %.3f | sperm minus baleen %.3f, chance range (90%%) %.3f to %.3f' % (
        name, a, z.mean(), (1 + (z >= a).sum()) / 4001, (a - z.mean()) / T.n, b, zb.mean(), (1 + (zb >= b).sum()) / 4001, (b - zb.mean()) / B.n, d, *np.percentile(null, [5, 95])))

print('3. near 0-10 days against days 31-120 (check.py, part 7): the difference between the kinds, whole winters drawn again, the same for both')
def calm(T):
    lag = np.abs(T.D[T.i] - T.D[T.j]); w = T.wint[T.i] - 1965; a = b = 0
    for y in s.SHIFTS:
        z = np.abs(lag - round(365.25 * y)); a += (z <= 10).sum(); b += ((z > 30) & (z <= 120)).sum()
    return (a + .5) / (b + .5), np.bincount(w[lag <= 10], minlength=60), np.bincount(w[(lag > 30) & (lag <= 120)], minlength=60), np.bincount(T.wint - 1965, minlength=60)
cb, nb, fb, wb = calm(B)
for name, T in (('all 340', S), ('one whale counted once', once(S))):
    c, n, f, w = calm(T); use = np.flatnonzero(w + wb); k = use[rng.integers(0, len(use), (5000, len(use)))]
    x = (n[k].sum(1) - c * f[k].sum(1)) / w[k].sum(1); y = (nb[k].sum(1) - cb * fb[k].sum(1)) / wb[k].sum(1)
    u = lambda c, n, f, w: (n.sum() - c * f.sum()) / w.sum()
    print('   %-23s sperm %.3f (%.3f to %.3f), baleen %.3f (%.3f to %.3f), difference %.3f (%.3f to %.3f)' % (
        name, u(c, n, f, w), *np.percentile(x, [5, 95]), u(cb, nb, fb, wb), *np.percentile(y, [5, 95]), u(c, n, f, w) - u(cb, nb, fb, wb), *np.percentile(x - y, [5, 95])))

print('4. could a near pair be one whale found twice? km a day between the two finds (days + 1, because a date may be off by hours)')
lag = np.abs(S.D[S.i] - S.D[S.j]); m = lag <= s.NEAR; v = s.km(S.L[S.i], S.L[S.j])[m] / (lag[m] + 1)
print('   near pairs %d; more than 50 km a day in %d, more than 100 in %d; %s' % (m.sum(), (v > 50).sum(), (v > 100).sum(), sorted(int(round(q)) for q in v)))
drop = np.zeros(S.n, bool)
for y, mo, d, la in ((1981, 4, 16, 40.64), (1986, 8, 2, 34.90), (1996, 9, 20, 35.77)): drop |= (S.D == date(y, mo, d).toordinal()) & (np.abs(S.L[:, 0] - la) < .02)
print('   second finds dropped:', drop.sum()); show('all three American pairs taken as one whale', S.sub(~drop), B)
