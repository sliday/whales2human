"""Checks chosen AFTER the score. usage: python -I check.py DIR"""
import sys, os, csv, math, collections, re
from datetime import date
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import strand as s


def shuffle_years(T, rng):
    """strand.shuffle_years with coasts and decades in a fixed order: there the order of a set changes from run to run, and so do the last digits"""
    D = T.D.copy(); dt = [date.fromordinal(int(o)) for o in T.D]; y = np.array([t.year for t in dt])
    for co in sorted(set(T.co)):
        for dec in sorted(set(y // 10)):
            k = np.flatnonzero((T.co == co) & (y // 10 == dec)); yy = rng.permutation(y[k])
            for a, b in zip(k, yy): D[a] = date(int(b), 1, 1).toordinal() + min(dt[a].timetuple().tm_yday, 365) - 1
    return D


s.shuffle_years = shuffle_years
d = sys.argv[1]; rows = s.load(d); G = list(s.SPECIES); KEEP = (s.NEAR, s.FAR, s.DMIN, s.DMAX, s.MERGE_KM, s.MERGE_D)


def line(name, regs=s.ALL, drop=s.KNOWN, keep=None, flat=False, groups=('sperm', 'baleen')):
    out = []
    for g in groups:
        T = s.Table(s.events(rows, regs, g)[0], drop)
        if keep is not None: T = T.sub(keep(T))
        r, a, b, c = s.ratio(T, T.D)
        if flat: c = (s.NEAR + .5) / (s.FAR - s.NEAR)
        n, f = s.by_winter(T, T.D); w = np.bincount(T.wint - 1965, minlength=60); use = np.flatnonzero(w); k = use[np.random.default_rng(3).integers(0, len(use), (4000, len(use)))]
        x = (n[k].sum(1) - c * f[k].sum(1)) / w[k].sum(1); lo, hi = np.percentile(x, [5, 95])
        out.append('%s n %d near %d ref %d c %.3f R %.2f extra %.3f (%.3f to %.3f)' % (g, T.n, a, b, c, (a + .5) / (b + .5) / c, (a - c * b) / T.n, lo, hi))
    print('%-44s' % name, ' | '.join(out))


print('1. second count without numpy, sperm whales')
def hav(a, b):
    p, q = math.radians(a[1]), math.radians(b[1]); h = math.sin((p - q) / 2)**2 + math.cos(p) * math.cos(q) * math.sin(math.radians(a[2] - b[2]) / 2)**2
    return 12742 * math.asin(math.sqrt(h))
pts = sorted((o, la, lo, reg) for reg, g, q, o, la, lo, co in rows if g == 'sperm'); grp = []
for x in pts:
    hit = [g for g in grp if any(x[3] == y[3] and x[0] - y[0] <= 7 and hav(x, y) <= 30 for y in g)]
    new = [x] + [y for g in hit for y in g]; grp = [g for g in grp if g not in hit] + [new]
wi = lambda o: date.fromordinal(o).year - (date.fromordinal(o).month < 7)
ev = [e for e in (min(g) for g in grp) if wi(e[0]) not in s.KNOWN]; near = ref = 0; pairs = []; has = set()
for i in range(len(ev)):
    for j in range(i):
        if 50 <= hav(ev[i], ev[j]) <= 300:
            lag = abs(ev[i][0] - ev[j][0])
            if lag <= 10: near += 1; pairs.append((min(ev[i][0], ev[j][0]), lag, hav(ev[i], ev[j]), ev[i][3])); has |= {i, j}
            elif lag <= 60: ref += 1
print('   strandings', len(ev), 'near', near, 'reference', ref, '| strandings with a neighbour', len(has))
print('   near pairs by winter', sorted(collections.Counter('%d/%02d' % (wi(p[0]), (wi(p[0]) + 1) % 100) for p in pairs).items()))
print('   by lag in days', sorted(collections.Counter(p[1] for p in pairs).items()))

print('2. other limits')
line('as planned', groups=G); line('season factor flat, 0.21', flat=True, groups=G)
for near, far in ((3, 60), (5, 60), (14, 60), (20, 90), (30, 120)):
    s.NEAR, s.FAR = near, far; line(f'near 0-{near}, reference to {far} days', groups=G)
s.NEAR, s.FAR = KEEP[:2]
for a, b in ((30, 300), (50, 150), (50, 200), (50, 500), (50, 1000)):
    s.DMIN, s.DMAX = a, b; line(f'{a}-{b} km', groups=G)
s.DMIN, s.DMAX = KEEP[2:4]
for a, b in ((10, 3), (50, 14)):
    s.MERGE_KM, s.MERGE_D = a, b; line(f'merged within {a} km and {b} days', groups=G)
s.MERGE_KM, s.MERGE_D = KEEP[4:]

print('3. places and seasons')
mon = lambda T: np.array([date.fromordinal(o).month for o in T.D])
line('November to March', keep=lambda T: np.isin(mon(T), (11, 12, 1, 2, 3)), groups=G)
line('North Sea and Channel (>50 N, east of 3 W)', ('EU',), keep=lambda T: (T.L[:, 0] > 50) & (T.L[:, 1] > -3) & ~((T.L[:, 0] > 58.7)), groups=G)
line('the same with the two known winters', ('EU',), (), lambda T: (T.L[:, 0] > 50) & (T.L[:, 1] > -3) & ~((T.L[:, 0] > 58.7)), groups=G)
line('Scotland and N England', ('EU',), keep=lambda T: T.co == 'Scotland and N England', groups=G)
line('since 1990', keep=lambda T: T.D >= date(1990, 1, 1).toordinal(), groups=G)
T = s.Table(s.events(rows, s.ALL, 'sperm')[0], ())
for w in s.KNOWN:
    k = T.wint == w; print('   winter', w, 'strandings in the tables', int(k.sum()), dict(collections.Counter(map(str, T.co[k]))))

print('4. weeks and winters: pairs 0-60 days apart against the same span 1, 2 and 1-3 years apart')
for g in G:
    T = s.Table(s.events(rows, s.ALL, g)[0]); lag = np.abs(T.D[T.i] - T.D[T.j]); z = [(np.abs(lag - round(365.25 * y)) <= 60).sum() / 2 for y in (1, 2, 3)]
    print('   %-7s 0-60 days %d; one year on %.0f, two %.0f, three %.0f; ratio to one year %.2f' % (g, (lag <= 60).sum(), *z, (lag <= 60).sum() / z[0]))

print('5. kinds that do bunch: winters with most near pairs, and the count without the first')
for g in ('beaked', 'pilot', 'baleen'):
    T = s.Table(s.events(rows, s.ALL, g)[0]); m = np.abs(T.D[T.i] - T.D[T.j]) <= s.NEAR; w = collections.Counter(T.wint[T.i][m]).most_common(3)
    print('   ', g, [(int(a), b) for a, b in w], dict(collections.Counter(map(str, T.q[T.i][m]))))
    line(f'   {g} without {w[0][0]}', drop=s.KNOWN + (int(w[0][0]),), groups=(g,))
B, D = (s.Table(s.events(rows, s.ALL, g)[0]) for g in ('beaked', 'sperm'))
r = s.boot(B, B.D, D, D.D, np.random.default_rng(5), 5000); print('    beaked against sperm: ratio of R %.2f to %.2f, extra difference %.3f to %.3f' % (*r[2], *r[5]))

print('6. the month window, seen in part 2, against 2,000 tables with years shuffled within coast and decade (all six windows tried are counted)')
W = ((3, 60), (5, 60), (10, 60), (14, 60), (20, 90), (30, 120)); rng = np.random.default_rng(11)
def six(T, D):
    o = []
    for s.NEAR, s.FAR in W: o.append(s.ratio(T, D)[0])
    s.NEAR, s.FAR = KEEP[:2]; return np.log(o)
for g in ('sperm', 'baleen'):
    T = s.Table(s.events(rows, s.ALL, g)[0]); obs = six(T, T.D); nul = np.array([six(T, s.shuffle_years(T, rng)) for _ in range(2000 if g == 'sperm' else 300)])
    m, sd = nul.mean(0), nul.std(0); z = (obs - m) / sd; zn = (nul - m) / sd
    print('   ', g, 'p by window', dict(zip(['0-%d' % a for a, _ in W], np.round((1 + (nul >= obs).sum(0)) / (len(nul) + 1), 4).tolist())), 'best of six: p %.4f' % ((1 + (zn.max(1) >= z.max()).sum()) / (len(nul) + 1)))
s.NEAR, s.FAR = 30, 120
S, B = (s.Table(s.events(rows, s.ALL, g)[0]) for g in ('sperm', 'baleen'))
r = s.boot(S, S.D, B, B.D, np.random.default_rng(5), 5000); print('    0-30 days, sperm against baleen, 90%%: ratio of R %.2f to %.2f, extra difference %.3f to %.3f' % (*r[2], *r[5]))
for name, k in (('north-west Europe', ~np.isin(S.co, s.OTHER)), ('Mediterranean and US', np.isin(S.co, s.OTHER)), ('Scotland and N England', S.co == 'Scotland and N England'), ('without Scotland and N England', S.co != 'Scotland and N England')):
    T = S.sub(k); q = s.ratio(T, T.D); print('    0-30 days,', name, 'n %d near %d ref %d c %.3f R %.2f' % (T.n, q[1], q[2], q[3], q[0]))
s.NEAR, s.FAR = KEEP[:2]

print('7. the same 0-10 days against a calmer reference, 31-120 days, which following over weeks cannot fill')
for g in G:
    T = s.Table(s.events(rows, s.ALL, g)[0]); lag = np.abs(T.D[T.i] - T.D[T.j]); a = b = 0; w = T.wint[T.i] - 1965
    for y in s.SHIFTS:
        z = np.abs(lag - round(365.25 * y)); a += (z <= 10).sum(); b += ((z > 30) & (z <= 120)).sum()
    c = (a + .5) / (b + .5); n = np.bincount(w[lag <= 10], minlength=60); f = np.bincount(w[(lag > 30) & (lag <= 120)], minlength=60); m = np.bincount(w[(lag > 10) & (lag <= 30)], minlength=60); W = np.bincount(T.wint - 1965, minlength=60)
    use = np.flatnonzero(W); k = use[np.random.default_rng(3).integers(0, len(use), (4000, len(use)))]; x = (n[k].sum(1) - c * f[k].sum(1)) / W[k].sum(1)
    print('   %-7s near %d, days 11-30 %d, days 31-120 %d, expected near %.1f, extra %.3f (%.3f to %.3f)' % (g, n.sum(), m.sum(), f.sum(), c * f.sum(), (n.sum() - c * f.sum()) / T.n, *np.percentile(x, [5, 95])))
